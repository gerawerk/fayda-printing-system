"""Role-based access control (RBAC) and operator authentication dependencies."""

import hmac
from dataclasses import dataclass
from typing import Callable, Literal

from fastapi import Depends, Header, HTTPException, status

from app.core.config import Settings, get_settings

Role = Literal["operator", "supervisor", "admin"]


@dataclass(frozen=True)
class OperatorContext:
    """Authenticated operator identity without sensitive PII."""

    operator_id: str
    role: Role


def _resolve_token_role(token: str, settings: Settings) -> OperatorContext | None:
    if settings.admin_api_key and hmac.compare_digest(token, settings.admin_api_key):
        return OperatorContext(operator_id="admin-key", role="admin")
    if settings.operator_api_key and hmac.compare_digest(
        token, settings.operator_api_key
    ):
        return OperatorContext(operator_id="operator-key", role="operator")
    return None


def get_current_operator(
    authorization: str | None = Header(default=None),
    x_api_key: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> OperatorContext:
    """Authenticate the caller via Bearer token or X-API-Key header."""
    if settings.app_env == "production" and not settings.auth_required:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication must be enabled in production.",
        )

    if not settings.auth_required:
        return OperatorContext(operator_id="dev-operator", role="admin")

    token = x_api_key
    if not token and authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication credentials.",
        )

    ctx = _resolve_token_role(token, settings)
    if not ctx:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials.",
        )
    return ctx


def require_role(*allowed_roles: Role) -> Callable[..., OperatorContext]:
    """Build a FastAPI dependency enforcing that the caller holds an allowed role."""

    def _checker(
        ctx: OperatorContext = Depends(get_current_operator),
    ) -> OperatorContext:
        if ctx.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{ctx.role}' is not authorized for this action.",
            )
        return ctx

    return _checker
