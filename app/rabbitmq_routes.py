from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool

from app.models import RabbitMQTaskCreate, RabbitMQTaskResponse
from producer.producer import get_rabbitmq_queue_name, publish_message

router = APIRouter()


@router.post("/send-task/", response_model=RabbitMQTaskResponse)
async def send_task(payload: RabbitMQTaskCreate):
    try:
        await run_in_threadpool(publish_message, payload.task)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"RabbitMQ недоступний: {exc}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"RabbitMQ недоступний: {exc}",
        ) from exc

    return RabbitMQTaskResponse(
        status="Завдання надіслано",
        task=payload.task,
        queue=get_rabbitmq_queue_name(),
    )
