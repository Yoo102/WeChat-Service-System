from __future__ import annotations

from functools import lru_cache

from redis import Redis

from app.core.config import settings


@lru_cache
def get_redis_client() -> Redis:
    return Redis.from_url(settings.redis_dsn, decode_responses=False)


def check_redis_connection() -> bool:
    return bool(get_redis_client().ping())
