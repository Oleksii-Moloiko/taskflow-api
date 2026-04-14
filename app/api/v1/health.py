from fastapi import APIRouter

from app.db.redis import get_redis_client
from app.db.session import check_database_connection

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():
    db_ok = check_database_connection()
    try:
        redis_ok = get_redis_client().ping()
    except Exception:
        redis_ok = False

    return {
        "status": "ok" if db_ok and redis_ok else "degraded",
        "service": "TaskFlow API",
        "dependencies": {
            "database": "ok" if db_ok else "error",
            "redis": "ok" if redis_ok else "error",
        },
    }
