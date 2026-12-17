"""Generic in-memory PDF inspection service powered by PyMuPDF."""

import hashlib
import logging
import re

import fitz

from app.core.exceptions import PdfValidationError
from app.schemas.pdf import (
    EmbeddedImageInfo,
    PageInspection,
    PdfInspectionResult,
    PdfMetadata,
)

logger = logging.getLogger(__name__)

POINTS_PER_INCH = 72.0
MM_PER_INCH = 25.4
A4_WIDTH_MM = 210.0
A4_HEIGHT_MM = 297.0
A4_TOLERANCE_MM = 5.0
SCANNED_TEXT_THRESHOLD = 20

ETHIOPIC_RE = re.compile(r"[\u1200-\u137F\u1380-\u139F\u2D80-\u2DDF\uAB00-\uAB2F]")
LATIN_RE = re.compile(r"[A-Za-z]")


def _pt_to_mm(points: float) -> float:
    return round(points * MM_PER_INCH / POINTS_PER_INCH, 2)


def _is_a4_approx(width_mm: float, height_mm: float) -> bool:
    portrait_match = (
        abs(width_mm - A4_WIDTH_MM) <= A4_TOLERANCE_MM
        and abs(height_mm - A4_HEIGHT_MM) <= A4_TOLERANCE_MM
    )
    landscape_match = (
        abs(width_mm - A4_HEIGHT_MM) <= A4_TOLERANCE_MM
        and abs(height_mm - A4_WIDTH_MM) <= A4_TOLERANCE_MM
    )
    return portrait_match or landscape_match


def _extract_page_images(doc: fitz.Document, page: fitz.Page) -> list[EmbeddedImageInfo]:
    """Inspect embedded images on a page without recompressing original bytes."""
    images: list[EmbeddedImageInfo] = []
    seen_xrefs: set[int] = set()

    for img_tuple in page.get_images(full=True):
        xref = int(img_tuple[0])
        if xref in seen_xrefs:
            continue
        seen_xrefs.add(xref)

        extracted = doc.extract_image(xref)
        if not extracted:
            continue
        raw_bytes: bytes = extracted.get("image", b"")
        cs_value = extracted.get("cs-name") or str(extracted.get("colorspace", "unknown"))
        images.append(
            EmbeddedImageInfo(
                xref=xref,
                width=int(extracted.get("width", 0)),
                height=int(extracted.get("height", 0)),
                ext=str(extracted.get("ext", "bin")),
                colorspace=str(cs_value),
                bpc=int(extracted.get("bpc", 0)),
                size_bytes=len(raw_bytes),
                sha256=hashlib.sha256(raw_bytes).hexdigest(),
            )
        )
    return images


def inspect_pdf_bytes(
    data: bytes,
    *,
    max_pages: int = 10,
    reject_scanned_pdf: bool = True,
) -> PdfInspectionResult:
    """Inspect an in-memory PDF stream for metadata, dimensions, text, and images."""
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception as exc:
        logger.warning("Rejected malformed PDF upload (size=%d)", len(data))
        raise PdfValidationError(
            code="MALFORMED_PDF",
            message="The uploaded file could not be parsed as a valid PDF.",
            status_code=400,
        ) from exc

    with doc:
        if doc.is_encrypted or doc.needs_pass:
            raise PdfValidationError(
                code="ENCRYPTED_PDF",
                message="Password-protected or encrypted PDFs are not supported.",
                status_code=422,
            )

        page_count = doc.page_count
        if page_count < 1:
            raise PdfValidationError(
                code="EMPTY_PDF_DOCUMENT",
                message="PDF document contains no pages.",
                status_code=422,
            )
        if page_count > max_pages:
            raise PdfValidationError(
                code="TOO_MANY_PAGES",
                message=f"PDF exceeds maximum allowed page count of {max_pages}.",
                status_code=422,
            )

        raw_meta = doc.metadata or {}
        metadata = PdfMetadata(
            title=raw_meta.get("title") or None,
            author=raw_meta.get("author") or None,
            subject=raw_meta.get("subject") or None,
            creator=raw_meta.get("creator") or None,
            producer=raw_meta.get("producer") or None,
            creation_date=raw_meta.get("creationDate") or None,
            mod_date=raw_meta.get("modDate") or None,
            pdf_format=raw_meta.get("format") or None,
            page_count=page_count,
        )

        pages: list[PageInspection] = []
        total_non_ws_chars = 0
        total_images = 0

        for idx in range(page_count):
            page = doc.load_page(idx)
            rect = page.rect
            width_mm = _pt_to_mm(rect.width)
            height_mm = _pt_to_mm(rect.height)
            text = page.get_text("text") or ""
            non_ws_chars = len("".join(text.split()))
            total_non_ws_chars += non_ws_chars

            page_images = _extract_page_images(doc, page)
            total_images += len(page_images)

            pages.append(
                PageInspection(
                    page_number=idx + 1,
                    width_pt=round(rect.width, 2),
                    height_pt=round(rect.height, 2),
                    width_mm=width_mm,
                    height_mm=height_mm,
                    is_a4_approx=_is_a4_approx(width_mm, height_mm),
                    text_length=len(text),
                    has_ethiopic_text=bool(ETHIOPIC_RE.search(text)),
                    has_latin_text=bool(LATIN_RE.search(text)),
                    extracted_text=text,
                    images=page_images,
                )
            )

        is_scanned = total_non_ws_chars < SCANNED_TEXT_THRESHOLD and total_images > 0
        if is_scanned and reject_scanned_pdf:
            logger.info(
                "Rejected scanned PDF (pages=%d, images=%d, size=%d)",
                page_count,
                total_images,
                len(data),
            )
            raise PdfValidationError(
                code="SCANNED_PDF_NOT_SUPPORTED",
                message=(
                    "Scanned image-only PDFs are not supported. "
                    "Please upload the original digital e-Fayda PDF."
                ),
                status_code=422,
            )

        logger.info(
            "Inspected PDF (pages=%d, images=%d, size=%d)",
            page_count,
            total_images,
            len(data),
        )

        return PdfInspectionResult(
            file_size_bytes=len(data),
            file_sha256=hashlib.sha256(data).hexdigest(),
            is_scanned_pdf=is_scanned,
            metadata=metadata,
            pages=pages,
            total_images=total_images,
            has_ethiopic_text=any(p.has_ethiopic_text for p in pages),
            has_latin_text=any(p.has_latin_text for p in pages),
        )
