"""Integration test for the HTTP adapter via the composed application."""

from fastapi.testclient import TestClient

from service_template.main import create_app


def test_healthz_returns_ok() -> None:
    client = TestClient(create_app())
    response = client.get("/healthz")
    assert response.status_code == 200
    body = response.json()
    assert body["health"] == "ok"
