"""Unit and API tests for the CR80 rendering engine."""

import fitz
import pytest
from fastapi.testclient import TestClient

from app.adapters.sample_adapter import SAMPLE_IDENTITY_PAYLOAD
from app.main import create_app
from app.schemas.fayda import FaydaIdentityFields
from app.services.cr80_renderer import (
    CR80_HEIGHT_MM,
    CR80_WIDTH_MM,
    mm_to_px,
    render_cr80_pdf,
    validate_raster_resolution,
)


def test_cr80_300_dpi_pixel_dimensions() -> None:
    assert mm_to_px(CR80_WIDTH_MM, 300) == 1011
    assert mm_to_px(CR80_HEIGHT_MM, 300) == 638
    assert validate_raster_resolution(1011, 638, min_dpi=300) is True
    assert validate_raster_resolution(800, 600, min_dpi=300) is False


def test_render_cr80_pdf_sample_produces_two_page_cr80_pdf() -> None:
    fields = FaydaIdentityFields(**SAMPLE_IDENTITY_PAYLOAD)
    pdf_bytes = render_cr80_pdf(fields, mode="SAMPLE", bleed_mm=0.0, include_back=True)

    assert pdf_bytes.startswith(b"%PDF-")
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        assert doc.page_count == 2
        page0 = doc.load_page(0)
        width_mm = page0.rect.width * 25.4 / 72.0
        height_mm = page0.rect.height * 25.4 / 72.0
        assert abs(width_mm - CR80_WIDTH_MM) < 0.2
        assert abs(height_mm - CR80_HEIGHT_MM) < 0.2
        assert "SAMPLE - NOT AN OFFICIAL ID" in page0.get_text("text")
    finally:
        doc.close()


def test_render_cr80_pdf_official_mode_raises_not_implemented() -> None:
    fields = FaydaIdentityFields(**SAMPLE_IDENTITY_PAYLOAD)
    with pytest.raises(NotImplementedError):
        render_cr80_pdf(fields, mode="OFFICIAL")


def test_render_endpoints() -> None:
    client = TestClient(create_app())

    spec_res = client.get("/api/v1/render/spec")
    assert spec_res.status_code == 200
    spec = spec_res.json()
    assert spec["trim_width_px"] == 1011
    assert spec["trim_height_px"] == 638

    pdf_res = client.post(
        "/api/v1/render/cr80-sample",
        json={"fields": SAMPLE_IDENTITY_PAYLOAD, "bleed_mm": 2.0, "include_back": True},
    )
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF-")
