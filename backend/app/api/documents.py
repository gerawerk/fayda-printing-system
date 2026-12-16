"""Document upload and generic PDF inspection endpoints."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.config import Settings, get_settings
from app.core.exceptions import PdfValidationError
from app.schemas.pdf import PdfInspectionResult
from app.services.pdf_inspector import inspect_pdf_bytes
from app.services.pdf_validator import validate_pdf_bytes, validate_upload_metadata

router = APIRouter(prefix="/documents", tags=["Documents"])

READ_CHUNK_BYTES = 1024 * 1024  # 1 MiB


async def _read_bounded_bytes(upload: UploadFile, max_bytes: int) -> bytes:
    """Read an uploaded file into memory while enforcing a hard size ceiling."""
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await upload.read(READ_CHUNK_BYTES)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise PdfValidationError(
                code="FILE_TOO_LARGE",
                message=f"File exceeds maximum allowed size of {max_bytes} bytes.",
                status_code=413,
            )
        chunks.append(chunk)
    return b"".join(chunks)


@router.post(
    "/inspect",
    response_model=PdfInspectionResult,
    summary="Inspect an uploaded PDF in memory",
)
async def inspect_document(
    file: UploadFile = File(..., description="Digital PDF document to inspect."),
    settings: Settings = Depends(get_settings),
) -> PdfInspectionResult:
    """Validate and inspect an uploaded PDF without storing it to disk."""
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    try:
        validate_upload_metadata(file.content_type, file.filename)
        pdf_bytes = await _read_bounded_bytes(file, max_bytes=max_bytes)
        validate_pdf_bytes(pdf_bytes, max_size_bytes=max_bytes)
        return inspect_pdf_bytes(
            pdf_bytes,
            max_pages=settings.max_pdf_pages,
            reject_scanned_pdf=settings.reject_scanned_pdf,
        )
    except PdfValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc
    finally:
        await file.close()
