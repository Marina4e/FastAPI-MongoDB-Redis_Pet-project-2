import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def resolve_database_name(mongo_url: str, explicit_database_name: str | None) -> str:
    if explicit_database_name:
        return explicit_database_name

    parsed = urlparse(mongo_url)
    database_name = parsed.path.lstrip("/")
    if database_name:
        return database_name

    raise RuntimeError(
        "DATABASE_NAME не задано у файлі .env і не знайдено в URI MongoDB"
    )


def _resolve_path(value: str, *, base_dir: Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return (base_dir / path).resolve()


@dataclass(frozen=True)
class Settings:
    base_dir: Path
    mongo_url: str
    database_name: str
    redis_url: str
    cache_ttl_seconds: int
    rabbitmq_url: str
    rabbitmq_queue: str
    rabbitmq_results_collection: str
    celery_broker_url: str
    celery_result_backend: str
    celery_timezone: str
    small_image_queue: str
    large_image_queue: str
    small_image_max_kb: int
    image_watermark_text: str
    media_root: Path
    broker_connection_timeout: int
    max_upload_size_mb: int
    image_jobs_collection: str
    flow_ui_url: str
    rabbitmq_ui_url: str
    mongo_express_url: str
    object_storage_mode: str
    cloudinary_url: str | None
    cloudinary_folder: str

    @property
    def sample_dir(self) -> Path:
        return self.media_root / "samples"

    @property
    def upload_dir(self) -> Path:
        return self.media_root / "uploads"

    @property
    def processed_dir(self) -> Path:
        return self.media_root / "processed"

    def ensure_media_dirs(self) -> None:
        self.media_root.mkdir(parents=True, exist_ok=True)
        self.sample_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    mongo_url = (
        os.getenv("MONGO_URL")
        or os.getenv("MONGODB_URL")
        or "mongodb://localhost:27017/todo_db"
    )
    database_name = resolve_database_name(mongo_url, os.getenv("DATABASE_NAME"))
    media_root = _resolve_path(
        os.getenv("IMAGE_PROCESSOR_MEDIA_ROOT", "media"),
        base_dir=BASE_DIR,
    )

    return Settings(
        base_dir=BASE_DIR,
        mongo_url=mongo_url,
        database_name=database_name,
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        cache_ttl_seconds=int(os.getenv("CACHE_TTL_SECONDS", "600")),
        rabbitmq_url=os.getenv(
            "RABBITMQ_URL", "amqp://guest:guest@localhost:5672/"
        ),
        rabbitmq_queue=os.getenv("RABBITMQ_QUEUE", "task_queue"),
        rabbitmq_results_collection=os.getenv(
            "RABBITMQ_RESULTS_COLLECTION", "task_results"
        ),
        celery_broker_url=os.getenv(
            "CELERY_BROKER_URL", "pyamqp://guest:guest@localhost//"
        ),
        celery_result_backend=os.getenv("CELERY_RESULT_BACKEND", "rpc://"),
        celery_timezone=os.getenv("CELERY_TIMEZONE", "Europe/Kiev"),
        small_image_queue=os.getenv("SMALL_IMAGE_QUEUE", "small_images"),
        large_image_queue=os.getenv("LARGE_IMAGE_QUEUE", "large_images"),
        small_image_max_kb=int(os.getenv("SMALL_IMAGE_MAX_KB", "1024")),
        image_watermark_text=os.getenv("IMAGE_WATERMARK_TEXT", "MiBrend 2026"),
        media_root=media_root,
        broker_connection_timeout=int(os.getenv("BROKER_CONNECTION_TIMEOUT", "2")),
        max_upload_size_mb=int(os.getenv("MAX_UPLOAD_SIZE_MB", "10")),
        image_jobs_collection=os.getenv("IMAGE_JOBS_COLLECTION", "image_jobs"),
        flow_ui_url=os.getenv("FLOWER_UI_URL", "http://127.0.0.1:5555"),
        rabbitmq_ui_url=os.getenv("RABBITMQ_UI_URL", "http://127.0.0.1:15672"),
        mongo_express_url=os.getenv(
            "MONGO_EXPRESS_URL",
            "http://127.0.0.1:8081/db/todo_db/todos",
        ),
        object_storage_mode=os.getenv("OBJECT_STORAGE_MODE", "local").lower(),
        cloudinary_url=os.getenv("CLOUDINARY_URL"),
        cloudinary_folder=os.getenv("CLOUDINARY_FOLDER", "fastapi-portfolio"),
    )
