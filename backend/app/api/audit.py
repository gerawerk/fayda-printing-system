"""Protected audit log endpoints (supervisor/admin only)."""

from fastapi import APIRouter, Depends

from app.core.rate_limit import enforce_rate_limit
from app.core.security import OperatorContext, require_role
from app.services.audit_logger import AuditEvent, AuditLogger, get_audit_logger

router = APIRouter(prefix="/audit", tags=["Audit"])


@router.get(
    "/events",
    response_model=list[AuditEvent],
    summary="List recent non-PII security audit events",
    dependencies=[Depends(enforce_rate_limit)],
)
def list_audit_events(
    limit: int = 100,
    actor: OperatorContext = Depends(require_role("supervisor", "admin")),
    audit_logger: AuditLogger = Depends(get_audit_logger),
) -> list[AuditEvent]:
    """Return recent non-PII audit events for authorized supervisors/admins."""
    audit_logger.log(
        event_type="AUDIT_LOG_VIEWED",
        actor_id=actor.operator_id,
        actor_role=actor.role,
        outcome="success",
    )
    return audit_logger.list_events(limit=min(max(limit, 1), 500))
