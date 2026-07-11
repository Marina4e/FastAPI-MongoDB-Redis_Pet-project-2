from datetime import UTC, datetime
from functools import lru_cache

from pymongo import MongoClient

from app.config import get_settings
from app.database import image_job_collection
from app.object_storage import StoredAsset

settings = get_settings()


@lru_cache
def get_sync_image_job_collection():
    client = MongoClient(
        settings.mongo_url,
        serverSelectionTimeoutMS=2000,
        connectTimeoutMS=2000,
        connect=False,
    )
    database = client[settings.database_name]
    return database.get_collection(settings.image_jobs_collection)


def _serialize_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.isoformat()


def serialize_image_job(document: dict) -> dict:
    return {
        "id": str(document["_id"]),
        "task_id": document["task_id"],
        "source_path": document["source_path"],
        "source_preview_url": document.get("source_preview_url"),
        "image_type": document["image_type"],
        "queue": document["queue"],
        "processing_mode": document["processing_mode"],
        "state": document["state"],
        "status_message": document.get("status_message"),
        "watermark_text": document.get("watermark_text"),
        "result": document.get("result"),
        "storage_provider": document.get("storage_provider", "local"),
        "storage_url": document.get("storage_url"),
        "created_at": _serialize_datetime(document.get("created_at")),
        "updated_at": _serialize_datetime(document.get("updated_at")),
        "completed_at": _serialize_datetime(document.get("completed_at")),
    }


async def create_image_job(document: dict) -> None:
    timestamp = datetime.now(UTC)
    document["created_at"] = timestamp
    document["updated_at"] = timestamp
    await image_job_collection.insert_one(document)


async def list_image_jobs(limit: int = 20) -> list[dict]:
    cursor = image_job_collection.find().sort("created_at", -1).limit(limit)
    return [serialize_image_job(document) for document in await cursor.to_list(limit)]


def mark_image_job_started(task_id: str) -> None:
    get_sync_image_job_collection().update_one(
        {"task_id": task_id},
        {
            "$set": {
                "state": "STARTED",
                "status_message": "Задача обробляється",
                "updated_at": datetime.now(UTC),
            }
        },
    )


def mark_image_job_finished(
    task_id: str,
    result: dict,
    stored_asset: StoredAsset | None = None,
) -> None:
    update_payload = {
        "state": "SUCCESS",
        "status_message": "Обробка завершена",
        "result": result,
        "updated_at": datetime.now(UTC),
        "completed_at": datetime.now(UTC),
    }
    if stored_asset and stored_asset.url:
        update_payload["storage_provider"] = stored_asset.provider
        update_payload["storage_url"] = stored_asset.url
    get_sync_image_job_collection().update_one(
        {"task_id": task_id},
        {"$set": update_payload},
    )


def mark_image_job_failed(task_id: str, error_message: str) -> None:
    get_sync_image_job_collection().update_one(
        {"task_id": task_id},
        {
            "$set": {
                "state": "FAILURE",
                "status_message": error_message,
                "updated_at": datetime.now(UTC),
                "completed_at": datetime.now(UTC),
            }
        },
    )
