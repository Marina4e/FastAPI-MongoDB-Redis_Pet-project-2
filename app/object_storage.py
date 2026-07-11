from dataclasses import dataclass
from pathlib import Path

from app.config import Settings, get_settings


@dataclass(frozen=True)
class StoredAsset:
    provider: str
    url: str
    public_id: str | None = None


class ObjectStorageService:
    def __init__(self, settings: Settings):
        self.settings = settings

    @property
    def is_cloudinary_enabled(self) -> bool:
        return (
            self.settings.object_storage_mode == "cloudinary"
            and bool(self.settings.cloudinary_url)
        )

    def upload_file(self, file_path: Path, *, folder: str) -> StoredAsset:
        if self.is_cloudinary_enabled:
            try:
                return self._upload_to_cloudinary(file_path, folder=folder)
            except Exception:
                return StoredAsset(provider="local-fallback", url="")
        return StoredAsset(provider="local", url="")

    def _upload_to_cloudinary(self, file_path: Path, *, folder: str) -> StoredAsset:
        import cloudinary
        import cloudinary.uploader

        cloudinary.config(cloudinary_url=self.settings.cloudinary_url)
        result = cloudinary.uploader.upload(
            str(file_path),
            folder=f"{self.settings.cloudinary_folder}/{folder}",
            use_filename=True,
            unique_filename=True,
            overwrite=False,
            resource_type="image",
        )
        return StoredAsset(
            provider="cloudinary",
            url=result["secure_url"],
            public_id=result.get("public_id"),
        )


object_storage_service = ObjectStorageService(get_settings())
