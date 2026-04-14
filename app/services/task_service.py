from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskUpdate

ALLOWED_SORT_FIELDS = {
    "created_at": Task.created_at,
    "due_date": Task.due_date,
    "priority": Task.priority,
}


def create_task(db: Session, task_data: TaskCreate, creator: User) -> Task:
    task = Task(
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        due_date=task_data.due_date,
        assignee_id=task_data.assignee_id,
        project_id=task_data.project_id,
        creator_id=creator.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task_by_id(db: Session, task_id: int) -> Task | None:
    return db.query(Task).filter(Task.id == task_id).first()


def get_task_for_user(db: Session, task_id: int, user: User) -> Task | None:
    query = db.query(Task).join(Project).filter(Task.id == task_id)
    if user.role != UserRole.ADMIN:
        query = query.filter((Project.owner_id == user.id) | (Task.assignee_id == user.id))
    return query.first()


def list_tasks_for_user(
    db: Session,
    user: User,
    page: int,
    page_size: int,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    assignee_id: int | None = None,
    project_id: int | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
) -> tuple[list[Task], int]:
    query = db.query(Task).join(Project)
    if user.role != UserRole.ADMIN:
        query = query.filter((Project.owner_id == user.id) | (Task.assignee_id == user.id))

    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if assignee_id:
        query = query.filter(Task.assignee_id == assignee_id)
    if project_id:
        query = query.filter(Task.project_id == project_id)

    sort_column = ALLOWED_SORT_FIELDS.get(sort_by, Task.created_at)
    sort_expression = sort_column.asc() if sort_order == "asc" else sort_column.desc()

    total = query.count()
    items = query.order_by(sort_expression).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def update_task(db: Session, task: Task, task_data: TaskUpdate) -> Task:
    updates = task_data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(task, field, value)

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()
