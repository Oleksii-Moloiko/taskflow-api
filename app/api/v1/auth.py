from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db_dep
from app.core.config import settings
from app.core.security import decode_token
from app.core.rate_limit import rate_limit
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshTokenRequest, TokenResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import (
    authenticate_user,
    create_tokens_for_user,
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_user_by_username,
)
from app.tasks.celery_tasks import send_welcome_email_task

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("auth-register"))],
)
def register(user_data: UserCreate, db: Session = Depends(get_db_dep)):
    existing_user = get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    existing_username = get_user_by_username(db, user_data.username)
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken",
        )

    user = create_user(db, user_data)
    if not settings.TESTING:
        try:
            send_welcome_email_task.delay(user.email, user.username)
        except Exception:
            pass
    return create_tokens_for_user(user)


@router.post("/login", response_model=TokenResponse, dependencies=[Depends(rate_limit("auth-login"))])
def login(login_data: LoginRequest, db: Session = Depends(get_db_dep)):
    user = authenticate_user(db, login_data.email, login_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    return create_tokens_for_user(user)


@router.post("/refresh", response_model=TokenResponse, dependencies=[Depends(rate_limit("auth-refresh"))])
def refresh_tokens(refresh_data: RefreshTokenRequest, db: Session = Depends(get_db_dep)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token",
    )

    try:
        payload = decode_token(refresh_data.refresh_token)
        user_id = payload.get("sub")
        token_type = payload.get("type")
    except ValueError:
        raise credentials_exception

    if not user_id or token_type != "refresh":
        raise credentials_exception

    user = get_user_by_id(db, int(user_id))
    if not user:
        raise credentials_exception

    return create_tokens_for_user(user)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
