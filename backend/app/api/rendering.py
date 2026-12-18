"""CR80 card rendering API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Response

from app.core.config import Settings, get_settings
from app.schemas.rendering import Cr80RenderRequest, Cr80SpecInfo
from app.services.cr80_renderer import (
    CR80_HEIGHT_MM,
    CR80_WIDTH_MM,
    TARGET_DPI,
    mm_to_px,
    render_cr80_pdf,
)
from app.services.font_manager import register_ethiopic_font

router = APIRouter(prefix="/render", tags=["Rendering"])


@router.get(
    "/spec",
    response_model=Cr80SpecInfo,
    summary="Return CR80 physical/raster specs and font status",
)
def get_cr80_spec(settings: Settings = Depends(get_settings)) -> Cr80SpecInfo:
    """Expose CR80 dimensions, target 300 DPI pixel size, and Ethiopic font state."""
    loaded, font_name = register_ethiopic_font(settings.fonts_dir)
    return Cr80SpecInfo(
        trim_width_mm=CR80_WIDTH_MM,
        trim_height_mm=CR80_HEIGHT_MM,
        target_dpi=TARGET_DPI,
        trim_width_px=mm_to_px(CR80_WIDTH_MM, TARGET_DPI),
        trim_height_px=mm_to_px(CR80_HEIGHT_MM, TARGET_DPI),
        ethiopic_font_loaded=loaded,
        ethiopic_font_name=font_name,
    )


@router.post(
    "/cr80-sample",
    summary="Render a non-official SAMPLE CR80 PDF in memory",
)
def render_cr80_sample(
    payload: Cr80RenderRequest,
    settings: Settings = Depends(get_settings),
) -> Response:
    """Generate a CR80 front/back PDF in SAMPLE mode."""
    try:
        pdf_bytes = render_cr80_pdf(
            payload.fields,
            mode=settings.print_mode,
            bleed_mm=payload.bleed_mm,
            include_back=payload.include_back,
            fonts_dir=settings.fonts_dir,
        )
    except NotImplementedError as exc:
        raise HTTPException(
            status_code=501,
            detail={"code": "OFFICIAL_TEMPLATE_PENDING", "message": str(exc)},
        ) from exc

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'inline; filename="sample-cr80.pdf"'},
    )
