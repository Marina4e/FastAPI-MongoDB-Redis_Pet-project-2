import app.health_routes as health_routes


def test_health_endpoint_returns_ok(monkeypatch, client):
    async def fake_ping_mongodb():
        return True

    async def fake_ping_redis():
        return True

    monkeypatch.setattr(health_routes, "ping_mongodb", fake_ping_mongodb)
    monkeypatch.setattr(health_routes, "ping_redis", fake_ping_redis)
    monkeypatch.setattr(health_routes, "check_rabbitmq_connection", lambda: True)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "services": {
            "mongodb": "ok",
            "redis": "ok",
            "rabbitmq": "ok",
        },
    }


def test_health_endpoint_returns_503_when_service_is_unavailable(monkeypatch, client):
    async def fake_ping_mongodb():
        return False

    async def fake_ping_redis():
        return True

    monkeypatch.setattr(health_routes, "ping_mongodb", fake_ping_mongodb)
    monkeypatch.setattr(health_routes, "ping_redis", fake_ping_redis)
    monkeypatch.setattr(health_routes, "check_rabbitmq_connection", lambda: True)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["status"] == "degraded"
    assert response.json()["services"]["mongodb"] == "unavailable"


def test_metrics_endpoint_is_exposed(client):
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "fastapi_portfolio_http_requests_total" in response.text


def test_service_link_redirects(client):
    flower = client.get("/links/flower", follow_redirects=False)
    rabbit = client.get("/links/rabbitmq", follow_redirects=False)
    database = client.get("/links/database", follow_redirects=False)

    assert flower.status_code in {302, 307}
    assert rabbit.status_code in {302, 307}
    assert database.status_code in {302, 307}
    assert flower.headers["location"]
    assert rabbit.headers["location"]
    assert database.headers["location"]
