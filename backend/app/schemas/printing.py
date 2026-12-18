from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.fayda import FaydaIdentityFields


class PrinterCalibration(BaseModel):
    """Printer alignment and scaling calibration parameters."""

    offset_x_mm: float = Field(default=0.0, ge=-20.0, le=20.0)
    offset_y_mm: float = Field(default=0.0, ge=-20.0, le=20.0)
    scale_x: float = Field(default=1.0, ge=0.9, le=1.1)
    scale_y: float = Field(default=1.0, ge=0.9, le=1.1)


class A4SheetRequest(BaseModel):
    """Request payload for generating an A4 print-ready imposition sheet."""

    cards: list[FaydaIdentityFields] = Field(min_length=1, max_length=8)
    bleed_mm: float = Field(default=2.0, ge=0.0, le=5.0)
    gap_mm: float = Field(default=4.0, ge=2.0, le=15.0)
    include_cut_guides: bool = Field(default=True)
    calibration: PrinterCalibration = Field(default_factory=PrinterCalibration)


class PrintJobSummary(BaseModel):
    """Non-PII print-job history record."""

    id: int
    job_type: Literal["CR80_SINGLE", "A4_SHEET"]
    print_mode: Literal["SAMPLE", "OFFICIAL"]
    card_count: int = Field(ge=1)
    status: Literal["completed", "failed"]
    operator_id: str
    created_at: datetime
