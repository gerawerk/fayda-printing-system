"""Template-independent CR80 PDF rendering engine (ReportLab + Pillow)."""

import io
from typing import Literal

from reportlab.lib.colors import Color, HexColor
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from app.schemas.fayda import FaydaIdentityFields
from app.services.font_manager import FALLBACK_LATIN_FONT, register_ethiopic_font

CR80_WIDTH_MM = 85.6
CR80_HEIGHT_MM = 53.98
TARGET_DPI = 300
MM_PER_INCH = 25.4


def mm_to_px(length_mm: float, dpi: int = TARGET_DPI) -> int:
    """Convert millimeters to pixels at the given DPI."""
    return round(length_mm / MM_PER_INCH * dpi)


def validate_raster_resolution(
    width_px: int,
    height_px: int,
    *,
    min_dpi: int = TARGET_DPI,
    target_width_mm: float = CR80_WIDTH_MM,
    target_height_mm: float = CR80_HEIGHT_MM,
) -> bool:
    """Verify an image meets minimum DPI requirements for CR80 printing."""
    required_w = mm_to_px(target_width_mm, min_dpi)
    required_h = mm_to_px(target_height_mm, min_dpi)
    return width_px >= required_w and height_px >= required_h


def _draw_sample_watermark(c: canvas.Canvas, width_pt: float, height_pt: float) -> None:
    c.saveState()
    c.setFillColor(Color(0.75, 0.25, 0.1, alpha=0.18))
    c.setFont("Helvetica-Bold", 11)
    c.translate(width_pt / 2.0, height_pt / 2.0)
    c.rotate(22)
    c.drawCentredString(0, 0, "SAMPLE - NOT AN OFFICIAL ID")
    c.restoreState()


def _draw_bleed_trim_box(
    c: canvas.Canvas,
    bleed_mm: float,
) -> None:
    if bleed_mm <= 0:
        return
    c.saveState()
    c.setStrokeColor(HexColor("#94a3b8"))
    c.setDash(2, 2)
    c.setLineWidth(0.4)
    c.rect(
        bleed_mm * mm,
        bleed_mm * mm,
        CR80_WIDTH_MM * mm,
        CR80_HEIGHT_MM * mm,
    )
    c.restoreState()


def render_cr80_pdf(
    fields: FaydaIdentityFields,
    *,
    mode: Literal["SAMPLE", "OFFICIAL"] = "SAMPLE",
    bleed_mm: float = 0.0,
    include_back: bool = True,
    fonts_dir: str = "/app/assets/fonts",
) -> bytes:
    """Render an in-memory CR80 card PDF (front and optional back).

    Raises NotImplementedError in OFFICIAL mode until approved Fayda templates
    and layout specifications are integrated.
    """
    if mode == "OFFICIAL":
        raise NotImplementedError(
            "Official Fayda CR80 templates and layout coordinates are pending approval."
        )

    ethiopic_loaded, ethiopic_font = register_ethiopic_font(fonts_dir)
    page_w_mm = CR80_WIDTH_MM + 2 * bleed_mm
    page_h_mm = CR80_HEIGHT_MM + 2 * bleed_mm
    page_w_pt = page_w_mm * mm
    page_h_pt = page_h_mm * mm
    ox = bleed_mm * mm
    oy = bleed_mm * mm

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(page_w_pt, page_h_pt))
    c.setTitle("Fayda CR80 SAMPLE Card")

    # Front page (SAMPLE)
    _draw_bleed_trim_box(c, bleed_mm)
    _draw_sample_watermark(c, page_w_pt, page_h_pt)

    c.setFillColor(HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(ox + 4 * mm, oy + (CR80_HEIGHT_MM - 6) * mm, "CR80 FRONT — SAMPLE")

    c.setFont(ethiopic_font if ethiopic_loaded else FALLBACK_LATIN_FONT, 8.5)
    am_text = fields.amharic_name if ethiopic_loaded else "[Ethiopic font pending]"
    c.drawString(ox + 24 * mm, oy + (CR80_HEIGHT_MM - 15) * mm, am_text)

    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(ox + 24 * mm, oy + (CR80_HEIGHT_MM - 21) * mm, fields.english_name)

    c.setFont("Helvetica", 6.5)
    c.drawString(
        ox + 24 * mm,
        oy + (CR80_HEIGHT_MM - 27) * mm,
        f"DOB (EC): {fields.ethiopian_dob}  |  (GC): {fields.gregorian_dob.isoformat()}",
    )
    c.drawString(ox + 24 * mm, oy + (CR80_HEIGHT_MM - 32) * mm, f"Sex: {fields.sex}")

    c.setStrokeColor(HexColor("#64748b"))
    c.rect(ox + 4 * mm, oy + 14 * mm, 17 * mm, 22 * mm)
    c.setFont("Helvetica", 5.5)
    c.drawCentredString(ox + 12.5 * mm, oy + 24 * mm, "PHOTO")
    c.showPage()

    # Back page (SAMPLE)
    if include_back:
        _draw_bleed_trim_box(c, bleed_mm)
        _draw_sample_watermark(c, page_w_pt, page_h_pt)

        c.setFillColor(HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 7.5)
        c.drawString(ox + 4 * mm, oy + (CR80_HEIGHT_MM - 6) * mm, "CR80 BACK — SAMPLE")

        c.setFont("Helvetica", 6.8)
        c.drawString(ox + 4 * mm, oy + (CR80_HEIGHT_MM - 15) * mm, f"Region: {fields.region}")
        c.drawString(
            ox + 4 * mm,
            oy + (CR80_HEIGHT_MM - 20) * mm,
            f"Zone/Sub-city: {fields.zone_or_subcity}",
        )
        c.drawString(
            ox + 4 * mm,
            oy + (CR80_HEIGHT_MM - 25) * mm,
            f"Woreda/Kebele: {fields.woreda_or_kebele}",
        )
        c.drawString(
            ox + 4 * mm,
            oy + (CR80_HEIGHT_MM - 30) * mm,
            f"Phone: {fields.phone_number}",
        )
        c.drawString(ox + 4 * mm, oy + 6 * mm, f"FCN: {fields.fcn}")

        c.setStrokeColor(HexColor("#64748b"))
        c.rect(ox + (CR80_WIDTH_MM - 22) * mm, oy + 12 * mm, 18 * mm, 18 * mm)
        c.setFont("Helvetica", 5.5)
        c.drawCentredString(
            ox + (CR80_WIDTH_MM - 13) * mm,
            oy + 20.5 * mm,
            "QR SLOT",
        )
        c.showPage()

    c.save()
    return buf.getvalue()
