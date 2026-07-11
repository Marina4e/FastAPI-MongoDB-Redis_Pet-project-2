import logging
from datetime import UTC, datetime
import re
from typing import Literal

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query
from pymongo import ReturnDocument
from pymongo.errors import PyMongoError
from redis.exceptions import RedisError

from app.cache import delete_cached_todo, get_cached_todo, set_cached_todo
from app.database import todo_collection
from app.models import MessageResponse, TodoCreate, TodoResponse

router = APIRouter()
logger = logging.getLogger(__name__)


def serialize_todo(todo: dict) -> TodoResponse:
    return TodoResponse(
        id=str(todo["_id"]),
        title=todo["title"],
        description=todo.get("description"),
        is_completed=todo["is_completed"],
        created_at=_serialize_datetime(todo.get("created_at")),
        updated_at=_serialize_datetime(todo.get("updated_at")),
    )


def _serialize_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.isoformat()


def build_todo_filters(
    search: str | None,
    status: Literal["all", "active", "completed"],
) -> dict:
    query: dict = {}

    if search:
        safe_search = re.escape(search)
        query["$or"] = [
            {"title": {"$regex": safe_search, "$options": "i"}},
            {"description": {"$regex": safe_search, "$options": "i"}},
        ]

    if status == "active":
        query["is_completed"] = False
    elif status == "completed":
        query["is_completed"] = True

    return query


def parse_object_id(task_id: str) -> ObjectId:
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Некоректний ID")
    return ObjectId(task_id)


async def invalidate_task_cache(task_id: str) -> None:
    try:
        await delete_cached_todo(task_id)
    except RedisError as exc:
        logger.warning("Помилка видалення Redis для task_id=%s: %s", task_id, exc)


@router.post("/", response_model=TodoResponse)
async def create_task(todo: TodoCreate):
    try:
        payload = todo.model_dump()
        timestamp = datetime.now(UTC)
        payload["created_at"] = timestamp
        payload["updated_at"] = timestamp
        result = await todo_collection.insert_one(payload)
        created_task = await todo_collection.find_one({"_id": result.inserted_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    if not created_task:
        raise HTTPException(status_code=500, detail="Не вдалося створити завдання")

    return serialize_todo(created_task)


@router.get("/", response_model=list[TodoResponse])
async def get_tasks(
    search: str | None = Query(default=None, max_length=100),
    status: Literal["all", "active", "completed"] = "all",
    limit: int = Query(default=100, ge=1, le=300),
):
    try:
        query = build_todo_filters(search, status)
        tasks = await todo_collection.find(query).sort("updated_at", -1).to_list(limit)
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    return [serialize_todo(task) for task in tasks]


@router.get("/{task_id}", response_model=TodoResponse)
async def get_task(task_id: str):
    object_id = parse_object_id(task_id)

    try:
        cached_task = await get_cached_todo(task_id)
        if cached_task:
            logger.info("Кеш знайдено для task_id=%s", task_id)
            return TodoResponse(**cached_task)
    except RedisError as exc:
        logger.warning("Помилка читання Redis для task_id=%s: %s", task_id, exc)

    try:
        task = await todo_collection.find_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    if not task:
        raise HTTPException(status_code=404, detail="Завдання не знайдено")

    serialized_task = serialize_todo(task)

    try:
        await set_cached_todo(task_id, serialized_task.model_dump())
    except RedisError as exc:
        logger.warning("Помилка запису Redis для task_id=%s: %s", task_id, exc)

    return serialized_task


@router.put("/{task_id}", response_model=TodoResponse)
async def update_task(task_id: str, todo: TodoCreate):
    object_id = parse_object_id(task_id)

    try:
        updated_task = await todo_collection.find_one_and_update(
            {"_id": object_id},
            {
                "$set": {
                    **todo.model_dump(),
                    "updated_at": datetime.now(UTC),
                }
            },
            return_document=ReturnDocument.AFTER,
        )
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    if not updated_task:
        raise HTTPException(status_code=404, detail="Завдання не знайдено")

    await invalidate_task_cache(task_id)
    return serialize_todo(updated_task)


@router.delete("/{task_id}", response_model=MessageResponse)
async def delete_task(task_id: str):
    object_id = parse_object_id(task_id)

    try:
        result = await todo_collection.delete_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    if not result.deleted_count:
        raise HTTPException(status_code=404, detail="Завдання не знайдено")

    await invalidate_task_cache(task_id)
    return MessageResponse(message="Завдання видалено")
