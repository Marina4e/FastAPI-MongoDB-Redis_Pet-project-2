import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.cache import ping_redis
from app.rabbitmq_routes import router as rabbitmq_router
from app.routes import router as todo_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(_: FastAPI):
    if await ping_redis():
        logger.info("Redis connection is available")
    else:
        logger.warning("Redis connection is unavailable")
    yield


app = FastAPI(title="FastAPI MongoDB Pet Project", lifespan=lifespan)

app.include_router(todo_router, prefix="/todos", tags=["To-Do List"])
app.include_router(rabbitmq_router, prefix="/rabbitmq", tags=["RabbitMQ"])


@app.get("/")
async def root():
    return {"message": "Welcome to the To-Do List API!"}
