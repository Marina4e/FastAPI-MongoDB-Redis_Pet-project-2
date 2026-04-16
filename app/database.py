import os
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

MONGO_URL = os.getenv("MONGO_URL") or os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME")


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

if not MONGO_URL:
    raise RuntimeError("MONGO_URL or MONGODB_URL is not set in the .env file")

client = AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=5000)
database = client[get_database_name(MONGO_URL, DATABASE_NAME)]
todo_collection = database.get_collection("todos")
