from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response, status

from app.core.config import Settings, get_settings
from app.infrastructure.database import check_database_connection
from app.schemas.health import HealthResponse, ReadinessResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service liveness check",
)
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return service liveness metadata without external dependency checks."""
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        print_mode=settings.print_mode,
        timestamp=datetime.now(timezone.utc),
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Service readiness check",
)
def readiness_check(response: Response) -> ReadinessResponse:
    """Verify required backing services (PostgreSQL) are reachable."""
    db_ok = check_database_connection()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ReadinessResponse(
        status="ready" if db_ok else "degraded",
        database="connected" if db_ok else "unavailable",
        timestamp=datetime.now(timezone.utc),
    )
