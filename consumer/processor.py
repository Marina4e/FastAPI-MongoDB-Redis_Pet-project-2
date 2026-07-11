import logging
import time
from datetime import UTC, datetime

from pymongo import MongoClient

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

mongo_client = MongoClient(
    settings.mongo_url,
    serverSelectionTimeoutMS=2000,
    connectTimeoutMS=2000,
)
database = mongo_client[settings.database_name]
results_collection = database.get_collection(settings.rabbitmq_results_collection)


def process_task(task: str) -> dict:
    """Імітує тривалу обробку завдання та зберігає результат у MongoDB."""
    logger.info("rabbitmq_task_processing_started task=%s", task)
    time.sleep(2)

    result_document = {
        "task": task,
        "status": "завершено",
        "processed_at": datetime.now(UTC),
    }
    insert_result = results_collection.insert_one(result_document)
    result_document["id"] = str(insert_result.inserted_id)

    logger.info(
        "rabbitmq_task_processing_completed task=%s document_id=%s",
        task,
        result_document["id"],
    )
    return result_document
