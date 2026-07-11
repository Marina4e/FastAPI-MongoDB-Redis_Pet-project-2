import logging
import time
from pathlib import Path

from app.image_history import mark_image_job_failed, mark_image_job_finished, mark_image_job_started
from app.object_storage import object_storage_service
from parallel_image_processor.celery_app import celery_app
from parallel_image_processor.settings import IMAGE_WATERMARK_TEXT, MEDIA_ROOT
from parallel_image_processor.utils import add_watermark, resize_image, to_storage_path

logger = logging.getLogger(__name__)


def _media_url(output_path: str) -> str | None:
    try:
        relative_path = Path(output_path).resolve().relative_to(MEDIA_ROOT.resolve())
    except ValueError:
        return None
    return f"/media/{relative_path.as_posix()}"


def _task_source_path(image_path: str) -> str:
    try:
        return to_storage_path(image_path)
    except ValueError:
        return image_path


@celery_app.task(bind=True)
def process_small_image(self, image_path: str) -> dict[str, str]:
    """Зменшує мале зображення в окремій черзі."""
    self.update_state(state="STARTED", meta={"image_path": image_path})
    task_id = self.request.id
    if task_id:
        mark_image_job_started(task_id)

    try:
        output_path = resize_image(image_path, size=(200, 200))
        storage_asset = object_storage_service.upload_file(
            Path(output_path),
            folder="processed",
        )
        time.sleep(2)
        result = {
            "status": "оброблено",
            "type": "small",
            "source": _task_source_path(image_path),
            "output": to_storage_path(output_path),
            "output_url": storage_asset.url or _media_url(output_path),
            "storage_provider": storage_asset.provider,
            "storage_url": storage_asset.url or None,
        }
        if task_id:
            mark_image_job_finished(task_id, result, storage_asset)
        logger.info(
            "image_task_completed task_id=%s type=small source=%s output=%s",
            task_id,
            image_path,
            output_path,
        )
        return result
    except Exception as exc:
        if task_id:
            mark_image_job_failed(task_id, str(exc))
        logger.exception(
            "image_task_failed task_id=%s type=small source=%s error=%s",
            task_id,
            image_path,
            exc,
        )
        raise


@celery_app.task(bind=True)
def process_large_image(
    self, image_path: str, watermark_text: str | None = None
) -> dict[str, str]:
    """Додає водяний знак до великого зображення в окремій черзі."""
    self.update_state(state="STARTED", meta={"image_path": image_path})
    task_id = self.request.id
    if task_id:
        mark_image_job_started(task_id)

    try:
        watermark = watermark_text or IMAGE_WATERMARK_TEXT
        output_path = add_watermark(image_path, watermark=watermark)
        storage_asset = object_storage_service.upload_file(
            Path(output_path),
            folder="processed",
        )
        time.sleep(5)
        result = {
            "status": "оброблено",
            "type": "large",
            "source": _task_source_path(image_path),
            "output": to_storage_path(output_path),
            "output_url": storage_asset.url or _media_url(output_path),
            "watermark": watermark,
            "storage_provider": storage_asset.provider,
            "storage_url": storage_asset.url or None,
        }
        if task_id:
            mark_image_job_finished(task_id, result, storage_asset)
        logger.info(
            "image_task_completed task_id=%s type=large source=%s output=%s",
            task_id,
            image_path,
            output_path,
        )
        return result
    except Exception as exc:
        if task_id:
            mark_image_job_failed(task_id, str(exc))
        logger.exception(
            "image_task_failed task_id=%s type=large source=%s error=%s",
            task_id,
            image_path,
            exc,
        )
        raise
