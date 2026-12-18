"""A4 print-sheet imposition and non-PII print-job history endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Response

from app.core.config import Settings, get_settings
from app.schemas.printing import A4SheetRequest, PrintJobSummary
from app.services.a4_imposition import render_a4_sheet_pdf
from app.services.job_history import InMemoryJobHistoryStore, get_job_history_store

router = APIRouter(prefix="/print", tags=["Printing"])


@router.post(
    "/a4-sheet-sample",
    summary="Generate an A4 imposition PDF sheet in SAMPLE mode",
)
def generate_a4_sheet(
    payload: A4SheetRequest,
    settings: Settings = Depends(get_settings),
    job_store: InMemoryJobHistoryStore = Depends(get_job_history_store),
) -> Response:
    """Render 1-8 CR80 cards onto an A4 sheet with cut/bleed guides."""
    try:
        pdf_bytes = render_a4_sheet_pdf(
            payload.cards,
            mode=settings.print_mode,
            bleed_mm=payload.bleed_mm,
            gap_mm=payload.gap_mm,
            include_cut_guides=payload.include_cut_guides,
            calibration=payload.calibration,
        )
    except NotImplementedError as exc:
        job_store.record_job(
            job_type="A4_SHEET",
            print_mode=settings.print_mode,
            card_count=len(payload.cards),
            status="failed",
            operator_id="system-dev",
        )
        raise HTTPException(
            status_code=501,
            detail={"code": "OFFICIAL_TEMPLATE_PENDING", "message": str(exc)},
        ) from exc

    job_store.record_job(
        job_type="A4_SHEET",
        print_mode=settings.print_mode,
        card_count=len(payload.cards),
        status="completed",
        operator_id="system-dev",
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'inline; filename="sample-a4-sheet.pdf"'},
    )


@router.get(
    "/jobs",
    response_model=list[PrintJobSummary],
    summary="List recent non-PII print-job history",
)
def list_print_jobs(
    limit: int = 50,
    job_store: InMemoryJobHistoryStore = Depends(get_job_history_store),
) -> list[PrintJobSummary]:
    """Return non-PII print-job metadata records."""
    return job_store.list_jobs(limit=min(max(limit, 1), 200))
