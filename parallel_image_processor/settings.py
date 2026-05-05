import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_ROOT = Path(os.getenv("IMAGE_PROCESSOR_MEDIA_ROOT", BASE_DIR / "media"))
PROCESSED_DIR = MEDIA_ROOT / "processed"

BROKER_URL = os.getenv("CELERY_BROKER_URL", "pyamqp://guest:guest@localhost//")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "rpc://")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = os.getenv("CELERY_TIMEZONE", "Europe/Kiev")

SMALL_IMAGE_QUEUE = os.getenv("SMALL_IMAGE_QUEUE", "small_images")
LARGE_IMAGE_QUEUE = os.getenv("LARGE_IMAGE_QUEUE", "large_images")
SMALL_IMAGE_MAX_KB = int(os.getenv("SMALL_IMAGE_MAX_KB", "1024"))
IMAGE_WATERMARK_TEXT = os.getenv("IMAGE_WATERMARK_TEXT", "MiBrend 2026")
