from __future__ import annotations

import time

from app.core.config import get_settings
from app.services.redis_client import get_redis
from redis.exceptions import RedisError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        settings = get_settings()

        if request.url.path in {"/docs", "/redoc", "/openapi.json", "/api/v1/health"}:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        window_bucket = int(time.time() // settings.rate_limit_window_seconds)
        key = f"ratelimit:{client_ip}:{window_bucket}"

        redis_client = get_redis()
        if redis_client is None:
            return await call_next(request)

        try:
            current_count = await redis_client.incr(key)
            if current_count == 1:
                await redis_client.expire(key, settings.rate_limit_window_seconds)
        except RedisError:
            return await call_next(request)

        if current_count > settings.rate_limit_requests:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please retry later."},
            )

        return await call_next(request)
