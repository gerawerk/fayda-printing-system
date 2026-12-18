"""Unit and API tests for A4 print-sheet imposition, calibration, and job history."""

import fitz
import pytest
from fastapi.testclient import TestClient

from app.adapters.sample_adapter import SAMPLE_IDENTITY_PAYLOAD
from app.main import create_app
from app.schemas.fayda import FaydaIdentityFields
from app.schemas.printing import PrinterCalibration
from app.services.a4_imposition import (
    A4_HEIGHT_MM,
    A4_WIDTH_MM,
    compute_a4_grid_positions,
    render_a4_sheet_pdf,
)


def test_compute_a4_grid_positions_bounds_and_count() -> None:
    positions = compute_a4_grid_positions(4, gap_mm=4.0)
    assert len(positions) == 4
    for x_mm, y_mm in positions:
        assert 0 < x_mm < A4_WIDTH_MM
        assert 0 < y_mm < A4_HEIGHT_MM

    with pytest.raises(ValueError):
        compute_a4_grid_positions(0)
    with pytest.raises(ValueError):
        compute_a4_grid_positions(9)


def test_render_a4_sheet_pdf_produces_a4_page() -> None:
    cards = [FaydaIdentityFields(**SAMPLE_IDENTITY_PAYLOAD) for _ in range(2)]
    pdf_bytes = render_a4_sheet_pdf(
        cards,
        mode="SAMPLE",
        calibration=PrinterCalibration(offset_x_mm=1.5, offset_y_mm=-1.0),
    )

    assert pdf_bytes.startswith(b"%PDF-")
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        assert doc.page_count == 1
        page = doc.load_page(0)
        width_mm = page.rect.width * 25.4 / 72.0
        height_mm = page.rect.height * 25.4 / 72.0
        assert abs(width_mm - A4_WIDTH_MM) < 0.5
        assert abs(height_mm - A4_HEIGHT_MM) < 0.5
        assert "SAMPLE - NOT AN OFFICIAL ID" in page.get_text("text")
    finally:
        doc.close()


def test_render_a4_sheet_official_raises_not_implemented() -> None:
    cards = [FaydaIdentityFields(**SAMPLE_IDENTITY_PAYLOAD)]
    with pytest.raises(NotImplementedError):
        render_a4_sheet_pdf(cards, mode="OFFICIAL")


def test_print_endpoints_and_non_pii_job_history() -> None:
    client = TestClient(create_app())
    res = client.post(
        "/api/v1/print/a4-sheet-sample",
        json={"cards": [SAMPLE_IDENTITY_PAYLOAD, SAMPLE_IDENTITY_PAYLOAD]},
    )
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"

    jobs_res = client.get("/api/v1/print/jobs")
    assert jobs_res.status_code == 200
    jobs = jobs_res.json()
    assert len(jobs) >= 1
    assert jobs[0]["job_type"] == "A4_SHEET"
    assert jobs[0]["card_count"] == 2
    assert "english_name" not in jobs[0]
