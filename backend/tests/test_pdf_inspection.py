"""Unit and API tests for secure PDF upload and PyMuPDF inspection."""

import io

import fitz
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core.exceptions import PdfValidationError
from app.main import create_app
from app.services.pdf_inspector import inspect_pdf_bytes
from app.services.pdf_validator import validate_pdf_bytes, validate_upload_metadata


def _build_text_pdf_bytes(text: str = "Fayda Sample Digital Document", pages: int = 1) -> bytes:
    """Create a minimal in-memory A4 PDF with accessible text."""
    doc = fitz.open()
    for _ in range(pages):
        page = doc.new_page(width=595.28, height=841.89)  # A4 in points
        page.insert_text((72, 72), text, fontsize=12)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _build_image_only_pdf_bytes() -> bytes:
    """Create an in-memory PDF containing only a raster image (simulating a scan)."""
    img_buf = io.BytesIO()
    Image.new("RGB", (100, 100), color=(20, 90, 160)).save(img_buf, format="PNG")
    doc = fitz.open()
    page = doc.new_page(width=595.28, height=841.89)
    page.insert_image(fitz.Rect(50, 50, 250, 250), stream=img_buf.getvalue())
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_validate_upload_metadata_rejects_bad_mime_and_extension() -> None:
    with pytest.raises(PdfValidationError) as exc_mime:
        validate_upload_metadata("image/png", "sample.pdf")
    assert exc_mime.value.code == "INVALID_MIME_TYPE"
    assert exc_mime.value.status_code == 415

    with pytest.raises(PdfValidationError) as exc_ext:
        validate_upload_metadata("application/pdf", "sample.txt")
    assert exc_ext.value.code == "INVALID_FILE_EXTENSION"
    assert exc_ext.value.status_code == 400


def test_validate_pdf_bytes_rejects_empty_oversized_and_bad_signature() -> None:
    with pytest.raises(PdfValidationError) as exc_empty:
        validate_pdf_bytes(b"", max_size_bytes=1024)
    assert exc_empty.value.code == "EMPTY_FILE"

    with pytest.raises(PdfValidationError) as exc_large:
        validate_pdf_bytes(b"%PDF-1.7" + b"0" * 100, max_size_bytes=20)
    assert exc_large.value.code == "FILE_TOO_LARGE"
    assert exc_large.value.status_code == 413

    with pytest.raises(PdfValidationError) as exc_sig:
        validate_pdf_bytes(b"NOT_A_PDF", max_size_bytes=1024)
    assert exc_sig.value.code == "INVALID_PDF_SIGNATURE"


def test_inspect_pdf_bytes_extracts_metadata_dimensions_and_text() -> None:
    pdf_bytes = _build_text_pdf_bytes("Fayda Integration Test Text")
    result = inspect_pdf_bytes(pdf_bytes)

    assert result.metadata.page_count == 1
    assert result.is_scanned_pdf is False
    assert result.has_latin_text is True
    assert result.total_images == 0
    assert result.pages[0].is_a4_approx is True
    assert "Fayda Integration Test Text" in result.pages[0].extracted_text


def test_inspect_pdf_bytes_rejects_scanned_pdf_by_default() -> None:
    scanned_bytes = _build_image_only_pdf_bytes()

    with pytest.raises(PdfValidationError) as exc:
        inspect_pdf_bytes(scanned_bytes, reject_scanned_pdf=True)
    assert exc.value.code == "SCANNED_PDF_NOT_SUPPORTED"
    assert exc.value.status_code == 422

    allowed = inspect_pdf_bytes(scanned_bytes, reject_scanned_pdf=False)
    assert allowed.is_scanned_pdf is True
    assert allowed.total_images == 1
    assert allowed.pages[0].images[0].width == 100
    assert allowed.pages[0].images[0].height == 100


def test_inspect_pdf_bytes_rejects_malformed_and_too_many_pages() -> None:
    with pytest.raises(PdfValidationError) as exc_bad:
        inspect_pdf_bytes(b"%PDF-1.4\ngarbage-not-a-pdf")
    assert exc_bad.value.code == "MALFORMED_PDF"

    multi_page = _build_text_pdf_bytes("Page text", pages=3)
    with pytest.raises(PdfValidationError) as exc_pages:
        inspect_pdf_bytes(multi_page, max_pages=2)
    assert exc_pages.value.code == "TOO_MANY_PAGES"


def test_inspect_endpoint_accepts_valid_pdf_and_rejects_non_pdf() -> None:
    client = TestClient(create_app())
    pdf_bytes = _build_text_pdf_bytes("API Endpoint Inspection")

    ok_res = client.post(
        "/api/v1/documents/inspect",
        files={"file": ("sample.pdf", pdf_bytes, "application/pdf")},
    )
    assert ok_res.status_code == 200
    body = ok_res.json()
    assert body["metadata"]["page_count"] == 1
    assert "API Endpoint Inspection" in body["pages"][0]["extracted_text"]

    bad_res = client.post(
        "/api/v1/documents/inspect",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert bad_res.status_code == 415
    assert bad_res.json()["detail"]["code"] == "INVALID_MIME_TYPE"
