import time
from pathlib import Path

from parallel_image_processor.celery_app import celery_app
from parallel_image_processor.settings import IMAGE_WATERMARK_TEXT, MEDIA_ROOT
from parallel_image_processor.utils import add_watermark, resize_image


def _media_url(output_path: str) -> str | None:
    try:
        relative_path = Path(output_path).resolve().relative_to(MEDIA_ROOT.resolve())
    except ValueError:
        return None
    return f"/media/{relative_path.as_posix()}"


@celery_app.task(bind=True)
def process_small_image(self, image_path: str) -> dict[str, str]:
    """Зменшує мале зображення в окремій черзі."""
    self.update_state(state="STARTED", meta={"image_path": image_path})
    output_path = resize_image(image_path, size=(200, 200))
    time.sleep(2)
    return {
        "status": "оброблено",
        "type": "small",
        "source": image_path,
        "output": output_path,
        "output_url": _media_url(output_path),
    }


@celery_app.task(bind=True)
def process_large_image(
    self, image_path: str, watermark_text: str | None = None
) -> dict[str, str]:
    """Додає водяний знак до великого зображення в окремій черзі."""
    self.update_state(state="STARTED", meta={"image_path": image_path})
    watermark = watermark_text or IMAGE_WATERMARK_TEXT
    output_path = add_watermark(image_path, watermark=watermark)
    time.sleep(5)
    return {
        "status": "оброблено",
        "type": "large",
        "source": image_path,
        "output": output_path,
        "output_url": _media_url(output_path),
        "watermark": watermark,
    }
