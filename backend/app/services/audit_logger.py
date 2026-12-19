"""PII-free security and operational audit logging service."""

from datetime import datetime, timezone

from pydantic import BaseModel, Field

FORBIDDEN_PII_KEYS = {
    "amharic_name",
    "english_name",
    "ethiopian_dob",
    "gregorian_dob",
    "phone_number",
    "fcn",
    "fin",
    "extracted_text",
}


class AuditEvent(BaseModel):
    """Non-PII audit log entry."""

    id: int
    event_type: str
    actor_id: str
    actor_role: str
    outcome: str
    metadata: dict[str, str | int | bool] = Field(default_factory=dict)
    timestamp: datetime


class AuditLogger:
    """Stores non-PII audit events and strips any forbidden PII keys."""

    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    def log(
        self,
        *,
        event_type: str,
        actor_id: str,
        actor_role: str,
        outcome: str,
        metadata: dict[str, str | int | bool] | None = None,
    ) -> AuditEvent:
        safe_meta = {
            k: v
            for k, v in (metadata or {}).items()
            if k.lower() not in FORBIDDEN_PII_KEYS
        }
        event = AuditEvent(
            id=len(self._events) + 1,
            event_type=event_type,
            actor_id=actor_id,
            actor_role=actor_role,
            outcome=outcome,
            metadata=safe_meta,
            timestamp=datetime.now(timezone.utc),
        )
        self._events.append(event)
        return event

    def list_events(self, limit: int = 100) -> list[AuditEvent]:
        return list(reversed(self._events[-limit:]))


_audit_logger = AuditLogger()


def get_audit_logger() -> AuditLogger:
    """Return the shared PII-free audit logger."""
    return _audit_logger
