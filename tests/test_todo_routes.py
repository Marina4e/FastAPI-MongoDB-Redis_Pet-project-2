from datetime import UTC, datetime

from bson import ObjectId

import app.routes as todo_routes


def test_build_todo_filters_supports_search_and_status():
    query = todo_routes.build_todo_filters("redis", "active")

    assert query["is_completed"] is False
    assert query["$or"][0]["title"]["$regex"] == "redis"
    assert query["$or"][1]["description"]["$options"] == "i"


def test_get_task_rejects_invalid_id(client):
    response = client.get("/todos/not-an-object-id")

    assert response.status_code == 400
    assert response.json()["detail"] == "Некоректний ID"


def test_get_task_returns_cached_value(monkeypatch, client):
    cached = {
        "id": "507f1f77bcf86cd799439011",
        "title": "Cached todo",
        "description": "From redis",
        "is_completed": True,
        "created_at": None,
        "updated_at": None,
    }

    async def fake_get_cached_todo(task_id: str):
        return cached

    class ForbiddenCollection:
        async def find_one(self, *_args, **_kwargs):
            raise AssertionError("MongoDB should not be called when cache hits")

    monkeypatch.setattr(todo_routes, "get_cached_todo", fake_get_cached_todo)
    monkeypatch.setattr(todo_routes, "todo_collection", ForbiddenCollection())

    response = client.get(f"/todos/{cached['id']}")

    assert response.status_code == 200
    assert response.json() == cached


def test_create_task_returns_created_document(monkeypatch, client):
    object_id = ObjectId()
    now = datetime.now(UTC)

    class FakeInsertResult:
        inserted_id = object_id

    class FakeCollection:
        async def insert_one(self, payload):
            assert payload["title"] == "Write README"
            assert payload["description"] == "Short and clear"
            assert payload["is_completed"] is False
            assert isinstance(payload["created_at"], datetime)
            assert isinstance(payload["updated_at"], datetime)
            return FakeInsertResult()

        async def find_one(self, query):
            assert query == {"_id": object_id}
            return {
                "_id": object_id,
                "title": "Write README",
                "description": "Short and clear",
                "is_completed": False,
                "created_at": now,
                "updated_at": now,
            }

    monkeypatch.setattr(todo_routes, "todo_collection", FakeCollection())

    response = client.post(
        "/todos/",
        json={
            "title": "Write README",
            "description": "Short and clear",
            "is_completed": False,
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": str(object_id),
        "title": "Write README",
        "description": "Short and clear",
        "is_completed": False,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
    }


def test_get_tasks_supports_filters(monkeypatch, client):
    class FakeCursor:
        def __init__(self, items):
            self.items = items

        def sort(self, *_args, **_kwargs):
            return self

        async def to_list(self, limit):
            return self.items[:limit]

    class FakeCollection:
        def find(self, query):
            assert query["is_completed"] is True
            assert query["$or"][0]["title"]["$regex"] == "celery"
            return FakeCursor(
                [
                    {
                        "_id": ObjectId(),
                        "title": "Celery task",
                        "description": "done",
                        "is_completed": True,
                        "created_at": None,
                        "updated_at": None,
                    }
                ]
            )

    monkeypatch.setattr(todo_routes, "todo_collection", FakeCollection())

    response = client.get("/todos/?search=celery&status=completed")

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Celery task"


def test_delete_task_returns_404_for_missing_document(monkeypatch, client):
    class FakeDeleteResult:
        deleted_count = 0

    class FakeCollection:
        async def delete_one(self, query):
            assert "_id" in query
            return FakeDeleteResult()

    monkeypatch.setattr(todo_routes, "todo_collection", FakeCollection())

    response = client.delete("/todos/507f1f77bcf86cd799439011")

    assert response.status_code == 404
    assert response.json()["detail"] == "Завдання не знайдено"
