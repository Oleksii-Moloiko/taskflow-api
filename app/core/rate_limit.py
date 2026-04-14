from collections.abc import Callable
from time import time

from fastapi import Depends, HTTPException, Request, status

from app.api.deps import get_current_user_optional
from app.core.config import settings
from app.db.redis import get_redis_client
from app.models.user import User


def rate_limit(namespace: str) -> Callable:
    def dependency(
        request: Request,
        current_user: User | None = Depends(get_current_user_optional),
    ) -> None:
        identifier = str(current_user.id) if current_user else request.client.host if request.client else "anonymous"
        window = int(time() // settings.RATE_LIMIT_WINDOW_SECONDS)
        key = f"rate-limit:{namespace}:{identifier}:{window}"

        try:
            current = get_redis_client().incr(key)
            if current == 1:
                get_redis_client().expire(key, settings.RATE_LIMIT_WINDOW_SECONDS)
        except Exception:
            return

        if current > settings.RATE_LIMIT_REQUESTS:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
            )

    return dependency
