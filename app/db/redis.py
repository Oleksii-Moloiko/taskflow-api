from functools import lru_cache

from redis import Redis

from app.core.config import settings


@lru_cache
def get_redis_client() -> Redis:
    return Redis.from_url(settings.REDIS_URL, decode_responses=True)


def close_redis() -> None:
    get_redis_client().close()
    get_redis_client.cache_clear()
