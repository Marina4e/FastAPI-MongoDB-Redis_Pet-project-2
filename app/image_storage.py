import re
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from PIL import Image, UnidentifiedImageError

from app.config import Settings, get_settings
from app.object_storage import StoredAsset, object_storage_service

SUPPORTED_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def _size_kb(path: Path) -> int:
    return max(1, round(path.stat().st_size / 1024))


def _sanitize_stem(filename: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_-]+", "-", filename.strip().lower())
    return normalized.strip("-") or "image"


class ImageStorageService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.media_root = settings.media_root.resolve()

    def to_storage_path(self, path: Path) -> str:
        return path.resolve().relative_to(self.media_root).as_posix()

    def to_public_url(self, path: Path) -> str:
        return f"/media/{self.to_storage_path(path)}"

    def list_gallery(self) -> list[dict[str, str | int]]:
        items: list[dict[str, str | int]] = []
        directories = (
            ("sample", self.settings.sample_dir),
            ("upload", self.settings.upload_dir),
        )

        for origin, directory in directories:
            if not directory.exists():
                continue

            for image_path in sorted(directory.iterdir()):
                if not image_path.is_file():
                    continue
                if image_path.suffix.lower() not in SUPPORTED_IMAGE_SUFFIXES:
                    continue

                items.append(self._build_image_info(image_path, origin=origin))

        return items

    def resolve_storage_path(self, image_path: str) -> Path:
        normalized = image_path.strip().replace("\\", "/")
        if not normalized:
            raise HTTPException(status_code=400, detail="Шлях до зображення порожній.")

        candidate = Path(normalized)
        if candidate.parts and candidate.parts[0].lower() == "media":
            candidate = Path(*candidate.parts[1:])

        resolved = (
            candidate.resolve()
            if candidate.is_absolute()
            else (self.media_root / candidate).resolve()
        )

        try:
            resolved.relative_to(self.media_root)
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail="Дозволено працювати лише з файлами всередині папки media/.",
            ) from exc

        if not resolved.is_file():
            raise HTTPException(status_code=404, detail="Зображення не знайдено.")

        if resolved.suffix.lower() not in SUPPORTED_IMAGE_SUFFIXES:
            raise HTTPException(
                status_code=400,
                detail="Підтримуються лише формати JPG, PNG та WEBP.",
            )

        return resolved

    async def save_upload(self, upload: UploadFile) -> dict[str, str | int]:
        filename = upload.filename or "uploaded-image"
        suffix = Path(filename).suffix.lower()
        if suffix not in SUPPORTED_IMAGE_SUFFIXES:
            raise HTTPException(
                status_code=400,
                detail="Підтримуються лише формати JPG, PNG та WEBP.",
            )

        safe_stem = _sanitize_stem(Path(filename).stem)
        destination = self.settings.upload_dir / f"{safe_stem}-{uuid4().hex[:8]}{suffix}"
        total_bytes = 0
        max_bytes = self.settings.max_upload_size_mb * 1024 * 1024

        with destination.open("wb") as buffer:
            while chunk := await upload.read(1024 * 1024):
                total_bytes += len(chunk)
                if total_bytes > max_bytes:
                    destination.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=413,
                        detail=(
                            "Файл завеликий. Максимальний розмір: "
                            f"{self.settings.max_upload_size_mb} MB."
                        ),
                    )
                buffer.write(chunk)

        await upload.close()

        try:
            await run_in_threadpool(self._verify_image, destination)
        except HTTPException:
            destination.unlink(missing_ok=True)
            raise

        storage_asset = await run_in_threadpool(
            object_storage_service.upload_file,
            destination,
            folder="upload",
        )
        return self._build_image_info(
            destination,
            origin="upload",
            storage_asset=storage_asset,
        )

    def _build_image_info(
        self,
        image_path: Path,
        *,
        origin: str,
        storage_asset: StoredAsset | None = None,
    ) -> dict[str, str | int]:
        return {
            "name": image_path.name,
            "image_path": self.to_storage_path(image_path),
            "preview_url": (
                storage_asset.url
                if storage_asset and storage_asset.url
                else self.to_public_url(image_path)
            ),
            "size_kb": _size_kb(image_path),
            "origin": origin,
            "storage_provider": storage_asset.provider if storage_asset else "local",
            "storage_url": storage_asset.url if storage_asset else None,
        }

    @staticmethod
    def _verify_image(path: Path) -> None:
        try:
            with Image.open(path) as image:
                image.verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise HTTPException(
                status_code=400,
                detail="Файл не схожий на валідне зображення.",
            ) from exc


storage_service = ImageStorageService(get_settings())
