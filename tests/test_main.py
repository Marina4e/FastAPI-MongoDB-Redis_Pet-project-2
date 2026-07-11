from app.rabbitmq_routes import get_rabbitmq_queue_name


def test_root_returns_project_links(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "FastAPI portfolio project is running.",
        "dashboard": "/dashboard",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics",
        "flower": "/links/flower",
        "rabbitmq": "/links/rabbitmq",
        "database_browser": "/links/database",
    }


def test_dashboard_returns_html(client):
    response = client.get("/dashboard")

    assert response.status_code == 200
    assert "Mongo Browser" in response.text
    assert "Історія обробки зображень" in response.text


def test_send_task_endpoint(monkeypatch, client):
    sent_tasks: list[str] = []

    def fake_publish_message(task: str) -> None:
        sent_tasks.append(task)

    monkeypatch.setattr("app.rabbitmq_routes.publish_message", fake_publish_message)

    response = client.post("/rabbitmq/send-task/", json={"task": "Привіт, RabbitMQ!"})

    assert response.status_code == 200
    assert response.json() == {
        "status": "Завдання надіслано",
        "task": "Привіт, RabbitMQ!",
        "queue": get_rabbitmq_queue_name(),
    }
    assert sent_tasks == ["Привіт, RabbitMQ!"]


def test_send_task_endpoint_returns_503_when_broker_is_unavailable(monkeypatch, client):
    def fake_publish_message(_: str) -> None:
        raise RuntimeError("broker down")

    monkeypatch.setattr("app.rabbitmq_routes.publish_message", fake_publish_message)

    response = client.post("/rabbitmq/send-task/", json={"task": "queue me"})

    assert response.status_code == 503
    assert response.json()["detail"] == "RabbitMQ недоступний: broker down"
