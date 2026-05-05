from pydantic import BaseModel
from typing import Optional


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    is_completed: bool = False


class TodoResponse(TodoCreate):
    id: str


class RabbitMQTaskCreate(BaseModel):
    task: str


class RabbitMQTaskResponse(BaseModel):
    status: str
    task: str
    queue: str


class ImageProcessRequest(BaseModel):
    image_path: str
    image_size_kb: int
    watermark_text: Optional[str] = None


class ImageProcessResponse(BaseModel):
    status: str
    task_id: str
    image_path: str
    image_type: str
    queue: str


class BulkImageProcessRequest(BaseModel):
    small_count: int = 50
    large_count: int = 50
    small_image_template: str = "path/to/small_image_{index}.jpg"
    large_image_template: str = "path/to/large_image_{index}.jpg"


class BulkImageProcessResponse(BaseModel):
    status: str
    total_published: int
    small_queue: str
    large_queue: str
    task_ids: list[str]


class ImageTaskStatusResponse(BaseModel):
    task_id: str
    state: str
    result: Optional[dict] = None
