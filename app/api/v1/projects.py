from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db_dep
from app.core.cache import build_cache_key, get_cached_json, invalidate_cache_prefixes, set_cached_json
from app.core.rate_limit import rate_limit
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectListResponse, ProjectResponse, ProjectUpdate
from app.services.project_service import (
    create_project,
    delete_project,
    get_project_for_user,
    list_projects_for_user,
    update_project,
)

router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
    dependencies=[Depends(rate_limit("projects"))],
)


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project_endpoint(
    project_data: ProjectCreate,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    project = create_project(db, project_data, current_user)
    invalidate_cache_prefixes([f"projects:user:{current_user.id}", "projects:user:admin"])
    return project


@router.get("", response_model=ProjectListResponse)
def list_projects_endpoint(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    user_scope = "admin" if current_user.role.value == "admin" else current_user.id
    cache_key = build_cache_key("projects", "user", user_scope, page, page_size)
    cached = get_cached_json(cache_key)
    if cached:
        return cached

    items, total = list_projects_for_user(db, current_user, page, page_size)
    payload = ProjectListResponse(
        items=[ProjectResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    ).model_dump(mode="json")
    set_cached_json(cache_key, payload)
    return payload


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project_endpoint(
    project_id: int,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    project = get_project_for_user(db, project_id, current_user)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project_endpoint(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    project = get_project_for_user(db, project_id, current_user)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    project = update_project(db, project, project_data)
    invalidate_cache_prefixes([f"projects:user:{current_user.id}", "projects:user:admin", "tasks"])
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project_endpoint(
    project_id: int,
    db: Session = Depends(get_db_dep),
    current_user: User = Depends(get_current_active_user),
):
    project = get_project_for_user(db, project_id, current_user)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    delete_project(db, project)
    invalidate_cache_prefixes([f"projects:user:{current_user.id}", "projects:user:admin", "tasks"])
