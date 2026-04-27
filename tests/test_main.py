from fastapi.testclient import TestClient

from app.main import app
from app.rabbitmq_routes import get_rabbitmq_queue_name


client = TestClient(app)


def test_root_returns_welcome_message():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the To-Do List API!"}


def test_send_task_endpoint(monkeypatch):
    sent_tasks: list[str] = []

    def fake_publish_message(task: str) -> None:
        sent_tasks.append(task)

    monkeypatch.setattr("app.rabbitmq_routes.publish_message", fake_publish_message)

    response = client.post("/rabbitmq/send-task/", json={"task": "Hello, RabbitMQ!"})

    assert response.status_code == 200
    assert response.json() == {
        "status": "Task sent",
        "task": "Hello, RabbitMQ!",
        "queue": get_rabbitmq_queue_name(),
    }
    assert sent_tasks == ["Hello, RabbitMQ!"]
