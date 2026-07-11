from celery import Celery

from parallel_image_processor.settings import (
    BROKER_CONNECTION_TIMEOUT,
    BROKER_URL,
    CELERY_ACCEPT_CONTENT,
    CELERY_RESULT_BACKEND,
    CELERY_RESULT_SERIALIZER,
    CELERY_TASK_SERIALIZER,
    CELERY_TIMEZONE,
    LARGE_IMAGE_QUEUE,
    SMALL_IMAGE_QUEUE,
)

celery_app = Celery(
    "parallel_image_processor",
    broker=BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=["parallel_image_processor.tasks"],
)

celery_app.conf.update(
    accept_content=CELERY_ACCEPT_CONTENT,
    task_serializer=CELERY_TASK_SERIALIZER,
    result_serializer=CELERY_RESULT_SERIALIZER,
    timezone=CELERY_TIMEZONE,
    broker_connection_timeout=BROKER_CONNECTION_TIMEOUT,
    task_publish_retry=False,
    task_routes={
        "parallel_image_processor.tasks.process_small_image": {
            "queue": SMALL_IMAGE_QUEUE,
        },
        "parallel_image_processor.tasks.process_large_image": {
            "queue": LARGE_IMAGE_QUEUE,
        },
    },
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_track_started=True,
)
