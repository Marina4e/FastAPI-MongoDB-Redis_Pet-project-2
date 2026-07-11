from typing import Literal

from pydantic import BaseModel, Field


class RootResponse(BaseModel):
    message: str
    dashboard: str
    docs: str
    health: str
    metrics: str
    flower: str
    rabbitmq: str
    database_browser: str


class MessageResponse(BaseModel):
    message: str


class TodoCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    is_completed: bool = False


class TodoResponse(TodoCreate):
    id: str
    created_at: str | None = None
    updated_at: str | None = None


class RabbitMQTaskCreate(BaseModel):
    task: str = Field(min_length=1, max_length=300)


class RabbitMQTaskResponse(BaseModel):
    status: str
    task: str
    queue: str


class StoredImageInfo(BaseModel):
    name: str
    image_path: str
    preview_url: str
    size_kb: int
    origin: Literal["sample", "upload"]
    storage_provider: str = "local"
    storage_url: str | None = None


class UploadedImageResponse(StoredImageInfo):
    status: str


class ImageProcessRequest(BaseModel):
    image_path: str = Field(min_length=1)
    processing_mode: Literal["auto", "small", "large"] = "auto"
    image_size_kb: int | None = Field(default=None, ge=1)
    watermark_text: str | None = Field(default=None, max_length=120)


class ImageProcessResponse(BaseModel):
    status: str
    task_id: str
    image_path: str
    image_type: Literal["small", "large"]
    queue: str
    detected_size_kb: int
    processing_mode: Literal["auto", "small", "large"]
    status_message: str | None = None


class BulkImageProcessRequest(BaseModel):
    small_count: int = Field(default=10, ge=0, le=200)
    large_count: int = Field(default=5, ge=0, le=200)
    small_image_path: str = "samples/small_landscape.jpg"
    large_image_path: str = "samples/large_banner.jpg"
    watermark_text: str | None = Field(default=None, max_length=120)


class BulkImageProcessResponse(BaseModel):
    status: str
    total_published: int
    small_queue: str
    large_queue: str
    task_ids: list[str]


class ImageTaskStatusResponse(BaseModel):
    task_id: str
    state: str
    result: dict | None = None


class ImageHistoryEntry(BaseModel):
    id: str
    task_id: str
    source_path: str
    source_preview_url: str | None = None
    image_type: Literal["small", "large"]
    queue: str
    processing_mode: Literal["auto", "small", "large"]
    state: str
    status_message: str | None = None
    watermark_text: str | None = None
    result: dict | None = None
    storage_provider: str = "local"
    storage_url: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    completed_at: str | None = None
