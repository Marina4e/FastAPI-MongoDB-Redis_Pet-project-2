import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.responses import RedirectResponse

from app.cache import ping_redis
from app.config import get_settings
from app.database import ping_mongodb
from app.health_routes import router as health_router
from app.image_routes import router as image_router
from app.models import RootResponse
from app.observability import RequestLoggingMiddleware
from app.rabbitmq_routes import router as rabbitmq_router
from app.routes import router as todo_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()
settings.ensure_media_dirs()

STATIC_DIR = settings.base_dir / "app" / "static"
MEDIA_DIR = settings.media_root


@asynccontextmanager
async def lifespan(_: FastAPI):
    redis_ok, mongo_ok = await asyncio.gather(ping_redis(), ping_mongodb())

    logger.info("Static dashboard available at /dashboard")
    logger.info("Redis status: %s", "ok" if redis_ok else "unavailable")
    logger.info("MongoDB status: %s", "ok" if mongo_ok else "unavailable")
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title="FastAPI Portfolio Project",
        lifespan=lifespan,
    )
    application.add_middleware(RequestLoggingMiddleware)

    application.include_router(todo_router, prefix="/todos", tags=["Список завдань"])
    application.include_router(
        rabbitmq_router, prefix="/rabbitmq", tags=["RabbitMQ"]
    )
    application.include_router(
        image_router, prefix="/images", tags=["Обробка зображень Celery"]
    )
    application.include_router(health_router, tags=["System"])
    application.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    application.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")

    @application.get("/", include_in_schema=False)
    async def root():
        return RedirectResponse("/dashboard", status_code=307)

    @application.get("/api", response_model=RootResponse)
    async def api_info():
        return RootResponse(
            message="FastAPI portfolio project is running.",
            dashboard="/dashboard",
            docs="/docs",
            health="/health",
            metrics="/metrics",
            flower="/links/flower" if settings.flow_ui_url.strip() else "",
            rabbitmq="/links/rabbitmq" if settings.rabbitmq_ui_url.strip() else "",
            database_browser=(
                "/links/database" if settings.mongo_express_url.strip() else ""
            ),
        )

    @application.get("/dashboard", include_in_schema=False)
    async def dashboard():
        return FileResponse(STATIC_DIR / "index.html")

    return application


app = create_app()
