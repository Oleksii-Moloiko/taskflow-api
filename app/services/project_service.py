from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.user import User, UserRole
from app.schemas.project import ProjectCreate, ProjectUpdate


def create_project(db: Session, project_data: ProjectCreate, owner: User) -> Project:
    project = Project(
        name=project_data.name,
        description=project_data.description,
        owner_id=owner.id,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_project_by_id(db: Session, project_id: int) -> Project | None:
    return db.query(Project).filter(Project.id == project_id).first()


def get_project_for_user(db: Session, project_id: int, user: User) -> Project | None:
    query = db.query(Project).filter(Project.id == project_id)
    if user.role != UserRole.ADMIN:
        query = query.filter(Project.owner_id == user.id)
    return query.first()


def list_projects_for_user(db: Session, user: User, page: int, page_size: int) -> tuple[list[Project], int]:
    query = db.query(Project)
    if user.role != UserRole.ADMIN:
        query = query.filter(Project.owner_id == user.id)

    total = query.count()
    items = (
        query.order_by(Project.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return items, total


def update_project(db: Session, project: Project, project_data: ProjectUpdate) -> Project:
    updates = project_data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(project, field, value)

    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()
