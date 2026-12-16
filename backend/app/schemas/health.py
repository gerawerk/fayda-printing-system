from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Liveness probe response."""

    status: Literal["ok"] = Field(description="Service liveness status.")
    service: str = Field(description="Service name.")
    version: str = Field(description="Service semantic version.")
    environment: str = Field(description="Active deployment environment.")
    print_mode: Literal["SAMPLE", "OFFICIAL"] = Field(
        description="Active card rendering mode."
    )
    timestamp: datetime = Field(description="UTC timestamp of the check.")


class ReadinessResponse(BaseModel):
    """Readiness probe response including dependency checks."""

    status: Literal["ready", "degraded"] = Field(description="Overall readiness.")
    database: Literal["connected", "unavailable"] = Field(
        description="Database connectivity status."
    )
    timestamp: datetime = Field(description="UTC timestamp of the check.")
