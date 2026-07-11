from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConfigurationError, InvalidURI, PyMongoError

from app.config import get_settings

settings = get_settings()

try:
    client = AsyncIOMotorClient(
        settings.mongo_url,
        serverSelectionTimeoutMS=2000,
        connectTimeoutMS=2000,
    )
except (ConfigurationError, InvalidURI) as exc:
    raise RuntimeError(
        "URI MongoDB некоректний. Перевірте MONGO_URL: якщо пароль містить "
        "символи @, /, :, ?, #, [, ], їх потрібно URL-encode."
    ) from exc

database = client[settings.database_name]
todo_collection = database.get_collection("todos")
image_job_collection = database.get_collection(settings.image_jobs_collection)


async def ping_mongodb() -> bool:
    try:
        await database.command("ping")
        return True
    except (PyMongoError, RuntimeError, OSError, AttributeError):
        return False
