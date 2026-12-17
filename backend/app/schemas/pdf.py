from pydantic import BaseModel, Field


class PdfMetadata(BaseModel):
    """Generic PDF document metadata."""

    title: str | None = None
    author: str | None = None
    subject: str | None = None
    creator: str | None = None
    producer: str | None = None
    creation_date: str | None = None
    mod_date: str | None = None
    pdf_format: str | None = None
    page_count: int = Field(ge=1)


class EmbeddedImageInfo(BaseModel):
    """Metadata for an embedded image extracted without recompression."""

    xref: int
    width: int = Field(ge=0)
    height: int = Field(ge=0)
    ext: str
    colorspace: str
    bpc: int = Field(ge=0, description="Bits per component.")
    size_bytes: int = Field(ge=0)
    sha256: str = Field(description="SHA-256 digest of original image bytes.")


class PageInspection(BaseModel):
    """Inspection summary for a single PDF page."""

    page_number: int = Field(ge=1)
    width_pt: float = Field(gt=0)
    height_pt: float = Field(gt=0)
    width_mm: float = Field(gt=0)
    height_mm: float = Field(gt=0)
    is_a4_approx: bool
    text_length: int = Field(ge=0)
    has_ethiopic_text: bool
    has_latin_text: bool
    extracted_text: str
    images: list[EmbeddedImageInfo] = Field(default_factory=list)


class PdfInspectionResult(BaseModel):
    """Complete generic inspection result for an uploaded PDF."""

    file_size_bytes: int = Field(gt=0)
    file_sha256: str
    is_scanned_pdf: bool
    metadata: PdfMetadata
    pages: list[PageInspection]
    total_images: int = Field(ge=0)
    has_ethiopic_text: bool
    has_latin_text: bool
