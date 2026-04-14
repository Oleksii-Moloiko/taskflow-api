from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db_dep, require_admin
from app.core.rate_limit import rate_limit
from app.models.user import User
from app.schemas.user import UserResponse

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(rate_limit("users"))],
)


@router.get("", response_model=list[UserResponse])
def list_users_endpoint(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db_dep),
):
    query = db.query(User).order_by(User.created_at.desc())
    return query.offset((page - 1) * page_size).limit(page_size).all()


@router.get("/me/profile", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.get("/{user_id}", response_model=UserResponse)
def get_user_endpoint(
    user_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db_dep),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
