from pydantic import BaseModel
from typing import Optional


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    is_completed: bool = False


class TodoResponse(TodoCreate):
    id: str
