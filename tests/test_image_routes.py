from dataclasses import replace
from io import BytesIO

from PIL import Image

import app.image_routes as image_routes
from app.config import get_settings
from app.image_routes import classify_image_queue
from app.image_storage import ImageStorageService
from parallel_image_processor.settings import (
    LARGE_IMAGE_QUEUE,
    SMALL_IMAGE_MAX_KB,
    SMALL_IMAGE_QUEUE,
)


def create_test_image(path, size=(32, 32), color=(40, 140, 90)) -> None:
    image = Image.new("RGB", size, color=color)
    image.save(path)


def build_temp_storage_service(tmp_path):
    settings = replace(get_settings(), media_root=tmp_path)
    settings.ensure_media_dirs()
    return ImageStorageService(settings)


def test_classify_small_image_queue():
    image_type, queue = classify_image_queue(SMALL_IMAGE_MAX_KB)

    assert image_type == "small"
    assert queue == SMALL_IMAGE_QUEUE


def test_classify_large_image_queue():
    image_type, queue = classify_image_queue(SMALL_IMAGE_MAX_KB + 1)

    assert image_type == "large"
    assert queue == LARGE_IMAGE_QUEUE


def test_classify_respects_forced_processing_mode():
    image_type, queue = classify_image_queue(1, processing_mode="large")

    assert image_type == "large"
    assert queue == LARGE_IMAGE_QUEUE


def test_library_endpoint_returns_relative_paths(monkeypatch, tmp_path, client):
    service = build_temp_storage_service(tmp_path)
    create_test_image(service.settings.sample_dir / "sample-card.jpg")
    create_test_image(service.settings.upload_dir / "my-upload.png")
    monkeypatch.setattr(image_routes, "storage_service", service)

    response = client.get("/images/library/")

    assert response.status_code == 200
    assert response.json() == [
        {
            "name": "sample-card.jpg",
            "image_path": "samples/sample-card.jpg",
            "preview_url": "/media/samples/sample-card.jpg",
            "size_kb": 1,
            "origin": "sample",
            "storage_provider": "local",
            "storage_url": None,
        },
        {
            "name": "my-upload.png",
            "image_path": "uploads/my-upload.png",
            "preview_url": "/media/uploads/my-upload.png",
            "size_kb": 1,
            "origin": "upload",
            "storage_provider": "local",
            "storage_url": None,
        },
    ]


def test_upload_image_endpoint_saves_file(monkeypatch, tmp_path, client):
    service = build_temp_storage_service(tmp_path)
    monkeypatch.setattr(image_routes, "storage_service", service)

    image_buffer = BytesIO()
    Image.new("RGB", (16, 16), color=(255, 0, 0)).save(image_buffer, format="PNG")
    image_buffer.seek(0)

    response = client.post(
        "/images/upload/",
        files={"file": ("portfolio-shot.png", image_buffer, "image/png")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "Файл збережено"
    assert payload["image_path"].startswith("uploads/portfolio-shot-")
    assert payload["preview_url"].startswith("/media/uploads/portfolio-shot-")
    assert payload["storage_provider"] == "local"
    assert (service.settings.media_root / payload["image_path"]).is_file()


def test_uploaded_image_path_can_be_processed_immediately(
    monkeypatch, tmp_path, client
):
    service = build_temp_storage_service(tmp_path)
    monkeypatch.setattr(image_routes, "storage_service", service)

    image_buffer = BytesIO()
    Image.new("RGB", (64, 64), color=(30, 60, 180)).save(image_buffer, format="PNG")
    image_buffer.seek(0)

    upload_response = client.post(
        "/images/upload/",
        files={"file": ("fresh-upload.png", image_buffer, "image/png")},
    )

    uploaded_path = upload_response.json()["image_path"]
    published = {}

    class FakeResult:
        id = "uploaded-task-id"

    class FakeTask:
        @staticmethod
        def apply_async(args, queue, retry):
            published["args"] = args
            published["queue"] = queue
            published["retry"] = retry
            return FakeResult()

    async def fake_create_image_job(document):
        published["history"] = document

    monkeypatch.setattr(image_routes, "_load_celery_tasks", lambda: (FakeTask(), FakeTask()))
    monkeypatch.setattr(image_routes, "create_image_job", fake_create_image_job)

    response = client.post(
        "/images/process/",
        json={"image_path": uploaded_path, "processing_mode": "small"},
    )

    assert response.status_code == 200
    assert response.json()["image_path"] == uploaded_path
    assert published["args"] == [str(service.settings.media_root / uploaded_path)]
    assert published["queue"] == SMALL_IMAGE_QUEUE
    assert published["retry"] is False
    assert published["history"]["source_path"] == uploaded_path


def test_upload_image_endpoint_rejects_non_image(monkeypatch, tmp_path, client):
    service = build_temp_storage_service(tmp_path)
    monkeypatch.setattr(image_routes, "storage_service", service)

    response = client.post(
        "/images/upload/",
        files={"file": ("notes.txt", BytesIO(b"hello"), "text/plain")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Підтримуються лише формати JPG, PNG та WEBP."


def test_image_history_endpoint_returns_items(monkeypatch, client):
    async def fake_list_image_jobs(limit=15):
        return [
            {
                "id": "1",
                "task_id": "task-1",
                "source_path": "samples/small_landscape.jpg",
                "source_preview_url": "/media/samples/small_landscape.jpg",
                "image_type": "small",
                "queue": "small_images",
                "processing_mode": "small",
                "state": "SUCCESS",
                "status_message": "done",
                "watermark_text": None,
                "result": None,
                "storage_provider": "local",
                "storage_url": None,
                "created_at": None,
                "updated_at": None,
                "completed_at": None,
            }
        ]

    monkeypatch.setattr(image_routes, "list_image_jobs", fake_list_image_jobs)

    response = client.get("/images/history/")

    assert response.status_code == 200
    assert response.json()[0]["task_id"] == "task-1"


def test_image_process_endpoint_publishes_to_small_queue(monkeypatch, tmp_path, client):
    service = build_temp_storage_service(tmp_path)
    create_test_image(service.settings.sample_dir / "small_image.jpg")
    monkeypatch.setattr(image_routes, "storage_service", service)

    recorded_history = []

    class FakeResult:
        id = "fake-task-id"

    class FakeTask:
        @staticmethod
        def apply_async(args, queue, retry):
            assert retry is False
            assert args == [str(service.settings.sample_dir / "small_image.jpg")]
            assert queue == SMALL_IMAGE_QUEUE
            return FakeResult()

    def fake_load_celery_tasks():
        return FakeTask(), FakeTask()

    async def fake_create_image_job(document):
        recorded_history.append(document)

    monkeypatch.setattr(image_routes, "_load_celery_tasks", fake_load_celery_tasks)
    monkeypatch.setattr(image_routes, "create_image_job", fake_create_image_job)

    response = client.post(
        "/images/process/",
        json={"image_path": "samples/small_image.jpg", "processing_mode": "small"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "Завдання опубліковано",
        "task_id": "fake-task-id",
        "image_path": "samples/small_image.jpg",
        "image_type": "small",
        "queue": SMALL_IMAGE_QUEUE,
        "detected_size_kb": 1,
        "processing_mode": "small",
        "status_message": "Завдання записано в MongoDB та поставлено в чергу.",
    }
    assert recorded_history[0]["task_id"] == "fake-task-id"


def test_image_process_endpoint_passes_watermark_to_large_queue(
    monkeypatch, tmp_path, client
):
    service = build_temp_storage_service(tmp_path)
    create_test_image(service.settings.sample_dir / "large_image.jpg", size=(800, 800))
    monkeypatch.setattr(image_routes, "storage_service", service)

    published = {}

    class FakeResult:
        id = "large-task-id"

    class FakeSmallTask:
        @staticmethod
        def apply_async(args, queue, retry):
            published["small"] = {"args": args, "queue": queue, "retry": retry}
            return FakeResult()

    class FakeLargeTask:
        @staticmethod
        def apply_async(args, queue, retry):
            published["large"] = {"args": args, "queue": queue, "retry": retry}
            return FakeResult()

    def fake_load_celery_tasks():
        return FakeSmallTask(), FakeLargeTask()

    async def fake_create_image_job(document):
        published["history"] = document

    monkeypatch.setattr(image_routes, "_load_celery_tasks", fake_load_celery_tasks)
    monkeypatch.setattr(image_routes, "create_image_job", fake_create_image_job)

    response = client.post(
        "/images/process/",
        json={
            "image_path": "samples/large_image.jpg",
            "processing_mode": "large",
            "watermark_text": "MiBrend 2026",
        },
    )

    assert response.status_code == 200
    assert response.json()["image_type"] == "large"
    assert response.json()["queue"] == LARGE_IMAGE_QUEUE
    assert published["large"] == {
        "args": [str(service.settings.sample_dir / "large_image.jpg"), "MiBrend 2026"],
        "queue": LARGE_IMAGE_QUEUE,
        "retry": False,
    }
    assert published["history"]["watermark_text"] == "MiBrend 2026"


def test_image_process_endpoint_rejects_path_outside_media(monkeypatch, tmp_path, client):
    service = build_temp_storage_service(tmp_path)
    monkeypatch.setattr(image_routes, "storage_service", service)

    response = client.post(
        "/images/process/",
        json={"image_path": "../secret.jpg", "processing_mode": "small"},
    )

    assert response.status_code == 400
    assert "лише з файлами всередині папки media" in response.json()["detail"]


def test_image_process_endpoint_returns_503_when_broker_is_down(
    monkeypatch, tmp_path, client
):
    service = build_temp_storage_service(tmp_path)
    create_test_image(service.settings.sample_dir / "small_image.jpg")
    monkeypatch.setattr(image_routes, "storage_service", service)

    class FakeTask:
        @staticmethod
        def apply_async(args, queue, retry):
            raise OSError("broker down")

    def fake_load_celery_tasks():
        return FakeTask(), FakeTask()

    monkeypatch.setattr(image_routes, "_load_celery_tasks", fake_load_celery_tasks)

    response = client.post(
        "/images/process/",
        json={"image_path": "samples/small_image.jpg", "processing_mode": "small"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "RabbitMQ або Celery зараз недоступні."


def test_image_task_status_endpoint_returns_result(monkeypatch, client):
    monkeypatch.setattr(
        image_routes,
        "_read_task_status",
        lambda task_id: (
            "SUCCESS",
            {"output_url": "/media/processed/result.jpg", "status": "оброблено"},
        ),
    )

    response = client.get("/images/tasks/fake-task-id")

    assert response.status_code == 200
    assert response.json() == {
        "task_id": "fake-task-id",
        "state": "SUCCESS",
        "result": {
            "output_url": "/media/processed/result.jpg",
            "status": "оброблено",
        },
    }
