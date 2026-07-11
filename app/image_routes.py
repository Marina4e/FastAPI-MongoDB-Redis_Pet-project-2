import logging
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from kombu.exceptions import OperationalError

from app.image_history import create_image_job, list_image_jobs
from app.image_storage import storage_service
from app.models import (
    BulkImageProcessRequest,
    BulkImageProcessResponse,
    ImageHistoryEntry,
    ImageProcessRequest,
    ImageProcessResponse,
    ImageTaskStatusResponse,
    StoredImageInfo,
    UploadedImageResponse,
)
from parallel_image_processor.settings import (
    LARGE_IMAGE_QUEUE,
    SMALL_IMAGE_MAX_KB,
    SMALL_IMAGE_QUEUE,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def classify_image_queue(
    image_size_kb: int, processing_mode: str = "auto"
) -> tuple[str, str]:
    if processing_mode == "small":
        return "small", SMALL_IMAGE_QUEUE
    if processing_mode == "large":
        return "large", LARGE_IMAGE_QUEUE
    if image_size_kb <= SMALL_IMAGE_MAX_KB:
        return "small", SMALL_IMAGE_QUEUE
    return "large", LARGE_IMAGE_QUEUE


def _load_celery_tasks():
    try:
        from parallel_image_processor.tasks import (
            process_large_image,
            process_small_image,
        )
    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Залежності Celery/Pillow не встановлені. "
                "Запустіть: pip install -r requirements.txt"
            ),
        ) from exc

    return process_small_image, process_large_image


def _publish_celery_task(task, args: list[str], queue: str):
    return task.apply_async(args=args, queue=queue, retry=False)


def _read_task_status(task_id: str) -> tuple[str, dict | None]:
    from celery.result import AsyncResult

    from parallel_image_processor.celery_app import celery_app

    async_result = AsyncResult(task_id, app=celery_app)
    result = async_result.result if async_result.ready() else None
    return async_result.state, result if isinstance(result, dict) else None


def _file_size_kb(path: Path) -> int:
    return max(1, round(path.stat().st_size / 1024))


@router.get("/library/", response_model=list[StoredImageInfo])
async def list_gallery_images():
    return storage_service.list_gallery()


@router.get("/samples/", response_model=list[StoredImageInfo])
async def list_sample_images():
    return storage_service.list_gallery()


@router.post("/upload/", response_model=UploadedImageResponse)
async def upload_image(file: UploadFile = File(...)):
    image_info = await storage_service.save_upload(file)
    return UploadedImageResponse(status="Файл збережено", **image_info)


@router.get("/history/", response_model=list[ImageHistoryEntry])
async def get_image_history(limit: int = 15):
    return await list_image_jobs(limit=limit)


@router.post("/process/", response_model=ImageProcessResponse)
async def process_image(payload: ImageProcessRequest):
    resolved_path = storage_service.resolve_storage_path(payload.image_path)
    detected_size_kb = _file_size_kb(resolved_path)
    routing_size_kb = payload.image_size_kb or detected_size_kb
    image_type, queue = classify_image_queue(
        routing_size_kb, payload.processing_mode
    )

    process_small_image, process_large_image = _load_celery_tasks()
    task = process_small_image if image_type == "small" else process_large_image
    args = [str(resolved_path)]
    if image_type == "large":
        args.append(payload.watermark_text)

    try:
        async_result = await run_in_threadpool(
            _publish_celery_task,
            task,
            args,
            queue,
        )
    except (OperationalError, OSError) as exc:
        logger.warning("Не вдалося опублікувати Celery-задачу: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="RabbitMQ або Celery зараз недоступні.",
        ) from exc

    source_image_path = storage_service.to_storage_path(resolved_path)
    try:
        await create_image_job(
            {
                "task_id": async_result.id,
                "source_path": source_image_path,
                "source_preview_url": storage_service.to_public_url(resolved_path),
                "image_type": image_type,
                "queue": queue,
                "processing_mode": payload.processing_mode,
                "state": "PENDING",
                "status_message": "Завдання опубліковано в Celery",
                "watermark_text": payload.watermark_text,
                "storage_provider": "local",
                "storage_url": None,
            }
        )
    except Exception as exc:
        logger.warning("Не вдалося записати image history в MongoDB: %s", exc)

    return ImageProcessResponse(
        status="Завдання опубліковано",
        task_id=async_result.id,
        image_path=source_image_path,
        image_type=image_type,
        queue=queue,
        detected_size_kb=detected_size_kb,
        processing_mode=payload.processing_mode,
        status_message="Завдання записано в MongoDB та поставлено в чергу.",
    )


@router.post("/process/bulk/", response_model=BulkImageProcessResponse)
async def process_images_bulk(payload: BulkImageProcessRequest):
    process_small_image, process_large_image = _load_celery_tasks()
    task_ids: list[str] = []

    small_path = storage_service.resolve_storage_path(payload.small_image_path)
    large_path = storage_service.resolve_storage_path(payload.large_image_path)

    try:
        for _ in range(payload.small_count):
            async_result = await run_in_threadpool(
                _publish_celery_task,
                process_small_image,
                [str(small_path)],
                SMALL_IMAGE_QUEUE,
            )
            task_ids.append(async_result.id)
            try:
                await create_image_job(
                    {
                        "task_id": async_result.id,
                        "source_path": storage_service.to_storage_path(small_path),
                        "source_preview_url": storage_service.to_public_url(small_path),
                        "image_type": "small",
                        "queue": SMALL_IMAGE_QUEUE,
                        "processing_mode": "small",
                        "state": "PENDING",
                        "status_message": "Завдання опубліковано в Celery",
                        "watermark_text": None,
                        "storage_provider": "local",
                        "storage_url": None,
                    }
                )
            except Exception as exc:
                logger.warning("Не вдалося записати image history в MongoDB: %s", exc)

        for _ in range(payload.large_count):
            async_result = await run_in_threadpool(
                _publish_celery_task,
                process_large_image,
                [str(large_path), payload.watermark_text],
                LARGE_IMAGE_QUEUE,
            )
            task_ids.append(async_result.id)
            try:
                await create_image_job(
                    {
                        "task_id": async_result.id,
                        "source_path": storage_service.to_storage_path(large_path),
                        "source_preview_url": storage_service.to_public_url(large_path),
                        "image_type": "large",
                        "queue": LARGE_IMAGE_QUEUE,
                        "processing_mode": "large",
                        "state": "PENDING",
                        "status_message": "Завдання опубліковано в Celery",
                        "watermark_text": payload.watermark_text,
                        "storage_provider": "local",
                        "storage_url": None,
                    }
                )
            except Exception as exc:
                logger.warning("Не вдалося записати image history в MongoDB: %s", exc)
    except (OperationalError, OSError) as exc:
        logger.warning("Не вдалося опублікувати пакет задач: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="RabbitMQ або Celery зараз недоступні.",
        ) from exc

    return BulkImageProcessResponse(
        status="Завдання опубліковано",
        total_published=len(task_ids),
        small_queue=SMALL_IMAGE_QUEUE,
        large_queue=LARGE_IMAGE_QUEUE,
        task_ids=task_ids,
    )


@router.get("/tasks/{task_id}", response_model=ImageTaskStatusResponse)
async def get_image_task_status(task_id: str):
    try:
        state, result = await run_in_threadpool(_read_task_status, task_id)
    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail="Залежність Celery не встановлена. Запустіть: pip install -r requirements.txt",
        ) from exc
    except (OperationalError, OSError) as exc:
        logger.warning("Не вдалося перевірити статус Celery-задачі: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="Сховище результатів Celery зараз недоступне.",
        ) from exc

    return ImageTaskStatusResponse(task_id=task_id, state=state, result=result)
