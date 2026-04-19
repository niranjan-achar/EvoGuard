from contextlib import asynccontextmanager

from app.api.v1.router import router as v1_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.middleware.rate_limit import RateLimitMiddleware
from app.services.redis_client import shutdown_redis, startup_redis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()
configure_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_: FastAPI):
    await startup_redis()
    yield
    await shutdown_redis()


app = FastAPI(
    title=settings.app_name,
    version=settings.model_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RateLimitMiddleware)

app.include_router(v1_router, prefix="/api/v1")
