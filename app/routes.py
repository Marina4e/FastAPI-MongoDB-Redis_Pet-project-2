import logging

from bson import ObjectId
from fastapi import APIRouter, HTTPException
from pymongo import ReturnDocument
from pymongo.errors import PyMongoError
from redis.exceptions import RedisError

from app.cache import delete_cached_todo, get_cached_todo, set_cached_todo
from app.database import todo_collection
from app.models import TodoCreate, TodoResponse

router = APIRouter()
logger = logging.getLogger(__name__)


def serialize_todo(todo: dict) -> TodoResponse:
    return TodoResponse(
        id=str(todo["_id"]),
        title=todo["title"],
        description=todo.get("description"),
        is_completed=todo["is_completed"],
    )


@router.post("/", response_model=TodoResponse)
async def create_task(todo: TodoCreate):
    try:
        new_task = todo.dict()
        result = await todo_collection.insert_one(new_task)
        created_task = await todo_collection.find_one({"_id": result.inserted_id})
        return serialize_todo(created_task)
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc


@router.get("/", response_model=list[TodoResponse])
async def get_tasks():
    try:
        tasks = await todo_collection.find().to_list(100)
        return [serialize_todo(task) for task in tasks]
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc


@router.get("/{task_id}", response_model=TodoResponse)
async def get_task(task_id: str):
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Некоректний ID")

    try:
        cached_task = await get_cached_todo(task_id)
        if cached_task:
            logger.info("Кеш знайдено для task_id=%s", task_id)
            print(f"Кеш знайдено для task_id={task_id}")
            return TodoResponse(**cached_task)
        logger.info("Кеш відсутній для task_id=%s", task_id)
        print(f"Кеш відсутній для task_id={task_id}")
    except RedisError as exc:
        logger.warning("Помилка читання Redis для task_id=%s: %s", task_id, exc)
        print(f"Помилка читання Redis для task_id={task_id}: {exc}")

    try:
        task = await todo_collection.find_one({"_id": ObjectId(task_id)})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    if not task:
        raise HTTPException(status_code=404, detail="Завдання не знайдено")

    serialized_task = serialize_todo(task)

    try:
        await set_cached_todo(task_id, serialized_task.model_dump())
        print(f"Завдання збережено в Redis для task_id={task_id}")
    except RedisError as exc:
        logger.warning("Помилка запису Redis для task_id=%s: %s", task_id, exc)
        print(f"Помилка запису Redis для task_id={task_id}: {exc}")

    return serialized_task


@router.put("/{task_id}", response_model=TodoResponse)
async def update_task(task_id: str, todo: TodoCreate):
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Некоректний ID")

    try:
        updated_task = await todo_collection.find_one_and_update(
            {"_id": ObjectId(task_id)},
            {"$set": todo.dict()},
            return_document=ReturnDocument.AFTER,
        )
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    if updated_task:
        try:
            await delete_cached_todo(task_id)
            print(f"Кеш очищено для task_id={task_id}")
        except RedisError as exc:
            logger.warning("Помилка видалення Redis для task_id=%s: %s", task_id, exc)
            print(f"Помилка видалення Redis для task_id={task_id}: {exc}")
        return serialize_todo(updated_task)

    raise HTTPException(status_code=404, detail="Завдання не знайдено")


@router.delete("/{task_id}")
async def delete_task(task_id: str):
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Некоректний ID")

    try:
        result = await todo_collection.delete_one({"_id": ObjectId(task_id)})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503, detail=f"База даних недоступна: {exc}"
        ) from exc

    if result.deleted_count:
        try:
            await delete_cached_todo(task_id)
            print(f"Кеш очищено для task_id={task_id}")
        except RedisError as exc:
            logger.warning("Помилка видалення Redis для task_id=%s: %s", task_id, exc)
            print(f"Помилка видалення Redis для task_id={task_id}: {exc}")
        return {"message": "Завдання видалено"}

    raise HTTPException(status_code=404, detail="Завдання не знайдено")
