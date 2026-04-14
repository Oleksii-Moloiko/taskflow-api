from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db_dep
from app.core.cache import build_cache_key, get_cached_json, invalidate_cache_prefixes, set_cached_json
from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.models.project import Project
from app.models.task import TaskPriority, TaskStatus
from app.models.user import User
from app.schemas.task import TaskCreate, TaskListResponse, TaskResponse, TaskUpdate
from app.services.auth_service import get_user_by_id
from app.services.project_service import get_project_for_user
from app.services.task_service import create_task, delete_task, get_task_for_user, list_tasks_for_user, update_task
from app.tasks.celery_tasks import send_task_assignment_email_task

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
    dependencies=[Depends(rate_limit("tasks"))],
)


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task_endpoint(
    task_data: TaskCreate,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    project = get_project_for_user(db, task_data.project_id, current_user)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if task_data.assignee_id and not get_user_by_id(db, task_data.assignee_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assignee not found")

    task = create_task(db, task_data, current_user)
    invalidate_cache_prefixes(["tasks"])
    _trigger_assignment_email(db, task.assignee_id, task.title, project)
    return task


@router.get("", response_model=TaskListResponse)
def list_tasks_endpoint(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status_filter: TaskStatus | None = Query(None, alias="status"),
    priority: TaskPriority | None = Query(None),
    assignee_id: int | None = Query(None),
    project_id: int | None = Query(None),
    sort_by: str = Query("created_at", pattern="^(created_at|due_date|priority)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    user_scope = "admin" if current_user.role.value == "admin" else current_user.id
    cache_key = build_cache_key(
        "tasks",
        "user",
        user_scope,
        page,
        page_size,
        status_filter,
        priority,
        assignee_id,
        project_id,
        sort_by,
        sort_order,
    )
    cached = get_cached_json(cache_key)
    if cached:
        return cached

    items, total = list_tasks_for_user(
        db=db,
        user=current_user,
        page=page,
        page_size=page_size,
        status=status_filter,
        priority=priority,
        assignee_id=assignee_id,
        project_id=project_id,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    payload = TaskListResponse(
        items=[TaskResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    ).model_dump(mode="json")
    set_cached_json(cache_key, payload)
    return payload


@router.get("/{task_id}", response_model=TaskResponse)
def get_task_endpoint(
    task_id: int,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    task = get_task_for_user(db, task_id, current_user)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task_endpoint(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    task = get_task_for_user(db, task_id, current_user)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task_data.assignee_id and not get_user_by_id(db, task_data.assignee_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assignee not found")

    previous_assignee_id = task.assignee_id
    task = update_task(db, task, task_data)
    invalidate_cache_prefixes(["tasks"])

    if task.assignee_id and task.assignee_id != previous_assignee_id:
        _trigger_assignment_email(db, task.assignee_id, task.title, task.project)

    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task_endpoint(
    task_id: int,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    task = get_task_for_user(db, task_id, current_user)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    delete_task(db, task)
    invalidate_cache_prefixes(["tasks"])


def _trigger_assignment_email(db: Session, assignee_id: int | None, task_title: str, project: Project) -> None:
    if not assignee_id:
        return

    assignee = get_user_by_id(db, assignee_id)
    if not assignee:
        return

    if settings.TESTING:
        return

    try:
        send_task_assignment_email_task.delay(assignee.email, task_title, project.name)
    except Exception:
        return
