from __future__ import annotations

from typing import Any

from app.core.config import get_settings
from redis.asyncio import Redis
from redis.exceptions import RedisError

_redis_client: Redis | None = None


async def startup_redis() -> None:
    global _redis_client
    settings = get_settings()
    _redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        await _redis_client.ping()
    except RedisError:
        _redis_client = None


async def shutdown_redis() -> None:
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None


def get_redis() -> Redis | None:
    return _redis_client


async def redis_get(key: str) -> str | None:
    if _redis_client is None:
        return None
    try:
        value = await _redis_client.get(key)
        return value
    except RedisError:
        return None


async def redis_setex(key: str, ttl_seconds: int, value: Any) -> None:
    if _redis_client is None:
        return
    try:
        await _redis_client.setex(key, ttl_seconds, value)
    except RedisError:
        return
