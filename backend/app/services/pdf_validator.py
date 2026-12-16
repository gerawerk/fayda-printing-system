"""Security and format validation for uploaded PDF byte streams."""

from app.core.exceptions import PdfValidationError

ALLOWED_MIME_TYPES = {"application/pdf", "application/x-pdf"}
PDF_MAGIC_PREFIX = b"%PDF-"


def validate_upload_metadata(
    content_type: str | None,
    filename: str | None,
) -> None:
    """Validate declared MIME type and filename extension before parsing."""
    if content_type and content_type.lower() not in ALLOWED_MIME_TYPES:
        raise PdfValidationError(
            code="INVALID_MIME_TYPE",
            message="Only PDF documents (application/pdf) are accepted.",
            status_code=415,
        )
    if filename and not filename.lower().endswith(".pdf"):
        raise PdfValidationError(
            code="INVALID_FILE_EXTENSION",
            message="Uploaded file must have a .pdf extension.",
            status_code=400,
        )


def validate_pdf_bytes(data: bytes, max_size_bytes: int) -> None:
    """Validate non-empty payload, size limit, and PDF magic-byte signature."""
    if not data:
        raise PdfValidationError(
            code="EMPTY_FILE",
            message="Uploaded file is empty.",
            status_code=400,
        )
    if len(data) > max_size_bytes:
        raise PdfValidationError(
            code="FILE_TOO_LARGE",
            message=f"File exceeds maximum allowed size of {max_size_bytes} bytes.",
            status_code=413,
        )
    header_window = data[:1024].lstrip()
    if not header_window.startswith(PDF_MAGIC_PREFIX):
        raise PdfValidationError(
            code="INVALID_PDF_SIGNATURE",
            message="File content does not match a valid PDF signature.",
            status_code=400,
        )
