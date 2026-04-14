import json
from collections.abc import Iterable

from app.core.config import settings
from app.db.redis import get_redis_client


def build_cache_key(prefix: str, *parts: object) -> str:
    normalized = ":".join(str(part) for part in parts)
    return f"{settings.APP_NAME}:{prefix}:{normalized}"


def get_cached_json(key: str) -> dict | list | None:
    try:
        value = get_redis_client().get(key)
    except Exception:
        return None

    if not value:
        return None
    return json.loads(value)


def set_cached_json(key: str, value: dict | list, ttl: int | None = None) -> None:
    ttl = ttl or settings.REDIS_CACHE_TTL_SECONDS
    try:
        get_redis_client().setex(key, ttl, json.dumps(value))
    except Exception:
        return


def invalidate_cache_prefixes(prefixes: Iterable[str]) -> None:
    try:
        client = get_redis_client()
        for prefix in prefixes:
            for key in client.scan_iter(match=f"{settings.APP_NAME}:{prefix}:*"):
                client.delete(key)
    except Exception:
        return
