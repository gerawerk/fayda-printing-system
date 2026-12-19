from pydantic import BaseModel, Field

from app.schemas.fayda import FaydaIdentityFields


class Cr80RenderRequest(BaseModel):
    """Request payload to render a SAMPLE CR80 card PDF."""

    fields: FaydaIdentityFields
    bleed_mm: float = Field(
        default=0.0,
        ge=0.0,
        le=5.0,
        description="Optional bleed margin in millimeters per edge.",
    )
    dpi: int = Field(
        default=300,
        ge=300,
        le=1200,
        description="Target print resolution (minimum 300 DPI).",
    )
    include_back: bool = Field(
        default=True,
        description="Include back side as page 2 of the CR80 PDF.",
    )


class Cr80SpecInfo(BaseModel):
    """Physical and raster specifications for CR80 card rendering."""

    trim_width_mm: float
    trim_height_mm: float
    target_dpi: int
    trim_width_px: int
    trim_height_px: int
    ethiopic_font_loaded: bool
    ethiopic_font_name: str
