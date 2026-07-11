from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from parallel_image_processor.settings import MEDIA_ROOT, PROCESSED_DIR


def _prepare_output_path(image_path: str, suffix: str) -> Path:
    source = Path(image_path)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    return PROCESSED_DIR / f"{source.stem}_{suffix}{source.suffix}"


def to_storage_path(path: str | Path) -> str:
    return Path(path).resolve().relative_to(MEDIA_ROOT.resolve()).as_posix()


def resize_image(image_path: str, size: tuple[int, int] = (200, 200)) -> str:
    output_path = _prepare_output_path(image_path, "small")

    with Image.open(image_path) as image:
        image.thumbnail(size)
        image.save(output_path)

    return str(output_path)


def add_watermark(image_path: str, watermark: str = "Mi BRAND 2026") -> str:
    output_path = _prepare_output_path(image_path, "watermarked")

    with Image.open(image_path).convert("RGBA") as image:
        overlay = Image.new("RGBA", image.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(overlay)
        font = ImageFont.load_default()

        margin = 24
        text_bbox = draw.textbbox((0, 0), watermark, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        position = (
            max(margin, image.width - text_width - margin),
            max(margin, image.height - text_height - margin),
        )

        draw.rectangle(
            (
                position[0] - 10,
                position[1] - 8,
                position[0] + text_width + 10,
                position[1] + text_height + 8,
            ),
            fill=(0, 0, 0, 110),
        )
        draw.text(position, watermark, fill=(255, 255, 255, 230), font=font)

        result = Image.alpha_composite(image, overlay).convert("RGB")
        result.save(output_path)

    return str(output_path)
