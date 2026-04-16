import json
import os
from pathlib import Path

from dotenv import load_dotenv
from redis.asyncio import Redis
from redis.exceptions import RedisError

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "60"))

redis_client = Redis.from_url(REDIS_URL, decode_responses=True)


def get_todo_cache_key(task_id: str) -> str:
    return f"todo:{task_id}"


async def get_cached_todo(task_id: str) -> dict | None:
    cached_value = await redis_client.get(get_todo_cache_key(task_id))
    if not cached_value:
        return None
    return json.loads(cached_value)


async def set_cached_todo(task_id: str, todo: dict) -> None:
    await redis_client.set(
        get_todo_cache_key(task_id),
        json.dumps(todo),
        ex=CACHE_TTL_SECONDS,
    )


async def delete_cached_todo(task_id: str) -> None:
    await redis_client.delete(get_todo_cache_key(task_id))


async def ping_redis() -> bool:
    try:
        return bool(await redis_client.ping())
    except RedisError:
        return False
