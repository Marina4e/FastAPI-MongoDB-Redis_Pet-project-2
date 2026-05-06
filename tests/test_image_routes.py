from fastapi.testclient import TestClient

import app.image_routes as image_routes
from app.image_routes import classify_image_queue
from app.main import app
from parallel_image_processor.settings import (
    LARGE_IMAGE_QUEUE,
    SMALL_IMAGE_MAX_KB,
    SMALL_IMAGE_QUEUE,
)


client = TestClient(app)


def test_classify_small_image_queue():
    image_type, queue = classify_image_queue(SMALL_IMAGE_MAX_KB)

    assert image_type == "small"
    assert queue == SMALL_IMAGE_QUEUE


def test_classify_large_image_queue():
    image_type, queue = classify_image_queue(SMALL_IMAGE_MAX_KB + 1)

    assert image_type == "large"
    assert queue == LARGE_IMAGE_QUEUE


def test_image_process_endpoint_publishes_to_small_queue(monkeypatch):
    class FakeResult:
        id = "fake-task-id"

    class FakeTask:
        @staticmethod
        def apply_async(args, queue):
            return FakeResult()

    def fake_load_celery_tasks():
        return FakeTask(), FakeTask()

    monkeypatch.setattr(image_routes, "_load_celery_tasks", fake_load_celery_tasks)

    response = client.post(
        "/images/process/",
        json={"image_path": "path/to/small_image.jpg", "image_size_kb": 512},
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "Завдання опубліковано",
        "task_id": "fake-task-id",
        "image_path": "path/to/small_image.jpg",
        "image_type": "small",
        "queue": SMALL_IMAGE_QUEUE,
    }


def test_image_process_endpoint_passes_watermark_to_large_queue(monkeypatch):
    published: dict = {}

    class FakeResult:
        id = "large-task-id"

    class FakeSmallTask:
        @staticmethod
        def apply_async(args, queue):
            published["small"] = {"args": args, "queue": queue}
            return FakeResult()

    class FakeLargeTask:
        @staticmethod
        def apply_async(args, queue):
            published["large"] = {"args": args, "queue": queue}
            return FakeResult()

    def fake_load_celery_tasks():
        return FakeSmallTask(), FakeLargeTask()

    monkeypatch.setattr(image_routes, "_load_celery_tasks", fake_load_celery_tasks)

    response = client.post(
        "/images/process/",
        json={
            "image_path": "path/to/large_image.jpg",
            "image_size_kb": SMALL_IMAGE_MAX_KB + 1,
            "watermark_text": "MiBrend 2026",
        },
    )

    assert response.status_code == 200
    assert response.json()["image_type"] == "large"
    assert response.json()["queue"] == LARGE_IMAGE_QUEUE
    assert published["large"] == {
        "args": ["path/to/large_image.jpg", "MiBrend 2026"],
        "queue": LARGE_IMAGE_QUEUE,
    }
