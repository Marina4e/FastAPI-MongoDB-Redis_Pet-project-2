from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool

from app.models import (
    BulkImageProcessRequest,
    BulkImageProcessResponse,
    ImageProcessRequest,
    ImageProcessResponse,
    ImageTaskStatusResponse,
)
from parallel_image_processor.settings import (
    LARGE_IMAGE_QUEUE,
    MEDIA_ROOT,
    SMALL_IMAGE_MAX_KB,
    SMALL_IMAGE_QUEUE,
)

router = APIRouter()
SAMPLE_IMAGE_DIR = MEDIA_ROOT / "samples"
SUPPORTED_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def classify_image_queue(image_size_kb: int) -> tuple[str, str]:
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


def _media_url(path: Path) -> str:
    relative_path = path.resolve().relative_to(MEDIA_ROOT.resolve())
    return f"/media/{relative_path.as_posix()}"


@router.get("/samples/")
async def list_sample_images():
    if not SAMPLE_IMAGE_DIR.exists():
        return []

    samples = []
    for image_path in sorted(SAMPLE_IMAGE_DIR.iterdir()):
        if image_path.suffix.lower() not in SUPPORTED_IMAGE_SUFFIXES:
            continue
        samples.append(
            {
                "name": image_path.name,
                "image_path": str(image_path),
                "preview_url": _media_url(image_path),
                "size_kb": max(1, round(image_path.stat().st_size / 1024)),
            }
        )
    return samples


@router.post("/process/", response_model=ImageProcessResponse)
async def process_image(payload: ImageProcessRequest):
    image_type, queue = classify_image_queue(payload.image_size_kb)
    process_small_image, process_large_image = _load_celery_tasks()
    task = process_small_image if image_type == "small" else process_large_image
    args = [payload.image_path]
    if image_type == "large":
        args.append(payload.watermark_text)

    async_result = await run_in_threadpool(
        task.apply_async,
        args=args,
        queue=queue,
    )

    return ImageProcessResponse(
        status="Завдання опубліковано",
        task_id=async_result.id,
        image_path=payload.image_path,
        image_type=image_type,
        queue=queue,
    )


@router.post("/process/bulk/", response_model=BulkImageProcessResponse)
async def process_images_bulk(payload: BulkImageProcessRequest):
    process_small_image, process_large_image = _load_celery_tasks()
    task_ids: list[str] = []

    for index in range(payload.small_count):
        image_path = payload.small_image_template.format(index=index)
        async_result = await run_in_threadpool(
            process_small_image.apply_async,
            args=[image_path],
            queue=SMALL_IMAGE_QUEUE,
        )
        task_ids.append(async_result.id)

    for index in range(payload.large_count):
        image_path = payload.large_image_template.format(index=index)
        async_result = await run_in_threadpool(
            process_large_image.apply_async,
            args=[image_path],
            queue=LARGE_IMAGE_QUEUE,
        )
        task_ids.append(async_result.id)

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
        from celery.result import AsyncResult
        from parallel_image_processor.celery_app import celery_app
    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail="Залежність Celery не встановлена. Запустіть: pip install -r requirements.txt",
        ) from exc

    async_result = await run_in_threadpool(AsyncResult, task_id, app=celery_app)
    result = async_result.result if async_result.ready() else None

    return ImageTaskStatusResponse(
        task_id=task_id,
        state=async_result.state,
        result=result if isinstance(result, dict) else None,
    )
