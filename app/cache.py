import json

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.config import get_settings

settings = get_settings()

redis_client = Redis.from_url(
    settings.redis_url,
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2,
)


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
        ex=settings.cache_ttl_seconds,
    )


async def delete_cached_todo(task_id: str) -> None:
    await redis_client.delete(get_todo_cache_key(task_id))


async def ping_redis() -> bool:
    try:
        return bool(await redis_client.ping())
    except (RedisError, RuntimeError, OSError, AttributeError):
        return False
