import os
import time
from datetime import datetime, UTC
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from pymongo import MongoClient

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

MONGO_URL = os.getenv("MONGO_URL") or os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME")
RESULTS_COLLECTION_NAME = os.getenv("RABBITMQ_RESULTS_COLLECTION", "task_results")

if not MONGO_URL:
    raise RuntimeError("MONGO_URL or MONGODB_URL is not set in the .env file")


def get_database_name(mongo_url: str, explicit_database_name: str | None) -> str:
    if explicit_database_name:
        return explicit_database_name

    parsed = urlparse(mongo_url)
    database_name = parsed.path.lstrip("/")
    if database_name:
        return database_name

    raise RuntimeError(
        "DATABASE_NAME is not set in the .env file and was not found in the MongoDB URI"
    )


mongo_client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
database = mongo_client[get_database_name(MONGO_URL, DATABASE_NAME)]
results_collection = database.get_collection(RESULTS_COLLECTION_NAME)


def process_task(task: str) -> dict:
    """Simulate a long-running task and save its result to MongoDB."""
    print(f"[x] Processing task: {task}")
    time.sleep(2)

    result_document = {
        "task": task,
        "status": "completed",
        "processed_at": datetime.now(UTC),
    }
    insert_result = results_collection.insert_one(result_document)
    result_document["id"] = str(insert_result.inserted_id)

    print(f"[x] Task completed and saved to MongoDB: {result_document['id']}")
    return result_document
