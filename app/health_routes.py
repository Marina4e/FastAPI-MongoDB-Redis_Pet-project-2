import asyncio

from fastapi import APIRouter, HTTPException, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from starlette.responses import RedirectResponse

from app.config import get_settings
from app.cache import ping_redis
from app.database import ping_mongodb
from app.observability import metrics_response
from producer.producer import check_rabbitmq_connection

router = APIRouter()
settings = get_settings()


def _configured_redirect_url(url: str, service_name: str) -> str:
    if url and url.strip():
        return url
    raise HTTPException(
        status_code=404,
        detail=f"{service_name} link is not configured for this environment.",
    )


@router.get("/health", include_in_schema=False)
async def health_check():
    mongo_ok, redis_ok, rabbit_ok = await asyncio.gather(
        ping_mongodb(),
        ping_redis(),
        run_in_threadpool(check_rabbitmq_connection),
    )

    overall_ok = all((mongo_ok, redis_ok, rabbit_ok))
    payload = {
        "status": "ok" if overall_ok else "degraded",
        "services": {
            "mongodb": "ok" if mongo_ok else "unavailable",
            "redis": "ok" if redis_ok else "unavailable",
            "rabbitmq": "ok" if rabbit_ok else "unavailable",
        },
    }

    return JSONResponse(
        status_code=status.HTTP_200_OK if overall_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
        content=payload,
    )


@router.get("/metrics", include_in_schema=False)
async def metrics():
    return metrics_response()


@router.get("/links/flower", include_in_schema=False)
async def open_flower():
    return RedirectResponse(_configured_redirect_url(settings.flow_ui_url, "Flower"))


@router.get("/links/rabbitmq", include_in_schema=False)
async def open_rabbitmq():
    return RedirectResponse(
        _configured_redirect_url(settings.rabbitmq_ui_url, "RabbitMQ UI")
    )


@router.get("/links/database", include_in_schema=False)
async def open_database_browser():
    return RedirectResponse(
        _configured_redirect_url(settings.mongo_express_url, "Mongo Browser")
    )
