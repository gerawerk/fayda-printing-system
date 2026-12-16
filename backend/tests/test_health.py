from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import create_app


def test_health_endpoint_returns_ok() -> None:
    """Liveness endpoint should return 200 and expected metadata."""
    client = TestClient(create_app())
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["print_mode"] in ("SAMPLE", "OFFICIAL")
    assert "timestamp" in payload


def test_ready_endpoint_returns_200_when_db_connected() -> None:
    """Readiness endpoint should return 200 when database check succeeds."""
    client = TestClient(create_app())
    with patch("app.api.health.check_database_connection", return_value=True):
        response = client.get("/api/v1/ready")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ready"
    assert payload["database"] == "connected"


def test_ready_endpoint_returns_503_when_db_unavailable() -> None:
    """Readiness endpoint should return 503 when database check fails."""
    client = TestClient(create_app())
    with patch("app.api.health.check_database_connection", return_value=False):
        response = client.get("/api/v1/ready")

    assert response.status_code == 503
    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["database"] == "unavailable"
