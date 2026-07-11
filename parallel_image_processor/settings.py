from app.config import get_settings

settings = get_settings()

BASE_DIR = settings.base_dir
MEDIA_ROOT = settings.media_root
PROCESSED_DIR = settings.processed_dir

BROKER_URL = settings.celery_broker_url
CELERY_RESULT_BACKEND = settings.celery_result_backend
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = settings.celery_timezone

SMALL_IMAGE_QUEUE = settings.small_image_queue
LARGE_IMAGE_QUEUE = settings.large_image_queue
SMALL_IMAGE_MAX_KB = settings.small_image_max_kb
IMAGE_WATERMARK_TEXT = settings.image_watermark_text
BROKER_CONNECTION_TIMEOUT = settings.broker_connection_timeout
