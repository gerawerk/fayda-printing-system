"""Security, RBAC, rate limiting, and PII-free audit logging tests."""

from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.core.rate_limit import SlidingWindowRateLimiter
from app.main import create_app
from app.services.audit_logger import AuditLogger


def test_audit_logger_strips_forbidden_pii_keys() -> None:
    logger = AuditLogger()
    event = logger.log(
        event_type="DOCUMENT_INSPECTED",
        actor_id="op-1",
        actor_role="operator",
        outcome="success",
        metadata={
            "page_count": 1,
            "english_name": "SHOULD BE STRIPPED",
            "fcn": "SHOULD BE STRIPPED",
        },
    )
    assert event.metadata == {"page_count": 1}


def test_rate_limiter_throttles_after_limit() -> None:
    limiter = SlidingWindowRateLimiter(window_seconds=60)
    assert limiter.check("127.0.0.1:/test", limit=2, now=100.0) is True
    assert limiter.check("127.0.0.1:/test", limit=2, now=101.0) is True
    assert limiter.check("127.0.0.1:/test", limit=2, now=102.0) is False
    assert limiter.check("127.0.0.1:/test", limit=2, now=161.0) is True


def test_rbac_enforces_tokens_and_roles() -> None:
    app = create_app()
    test_settings = Settings(
        app_env="staging",
        auth_required=True,
        operator_api_key="op-secret",
        admin_api_key="admin-secret",
    )
    app.dependency_overrides[get_settings] = lambda: test_settings
    client = TestClient(app)

    unauth = client.get("/api/v1/audit/events")
    assert unauth.status_code == 401

    forbidden = client.get(
        "/api/v1/audit/events",
        headers={"X-API-Key": "op-secret"},
    )
    assert forbidden.status_code == 403

    ok = client.get(
        "/api/v1/audit/events",
        headers={"Authorization": "Bearer admin-secret"},
    )
    assert ok.status_code == 200
    assert len(ok.json()) >= 1
