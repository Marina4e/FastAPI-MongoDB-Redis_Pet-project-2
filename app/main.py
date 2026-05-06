import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.cache import ping_redis
from app.image_routes import router as image_router
from app.rabbitmq_routes import router as rabbitmq_router
from app.routes import router as todo_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "app" / "static"
MEDIA_DIR = BASE_DIR / "media"

@asynccontextmanager
async def lifespan(_: FastAPI):
    if await ping_redis():
        logger.info("З'єднання з Redis доступне")
    else:
        logger.warning("З'єднання з Redis недоступне")
    yield


app = FastAPI(title="Навчальний проєкт FastAPI MongoDB", lifespan=lifespan)

app.include_router(todo_router, prefix="/todos", tags=["Список завдань"])
app.include_router(rabbitmq_router, prefix="/rabbitmq", tags=["RabbitMQ"])
app.include_router(image_router, prefix="/images", tags=["Обробка зображень Celery"])
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")


@app.get("/")
async def root():
    return {"message": "Ласкаво просимо до API списку завдань!"}


@app.get("/dashboard", include_in_schema=False)
async def dashboard():
    return FileResponse(STATIC_DIR / "index.html")
