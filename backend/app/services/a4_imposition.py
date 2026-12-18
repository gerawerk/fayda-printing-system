"""A4 print-sheet imposition engine with cut/bleed guides and printer calibration."""

import io
from typing import Literal

from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from app.schemas.fayda import FaydaIdentityFields
from app.schemas.printing import PrinterCalibration

A4_WIDTH_MM = 210.0
A4_HEIGHT_MM = 297.0
CR80_WIDTH_MM = 85.6
CR80_HEIGHT_MM = 53.98


def compute_a4_grid_positions(
    card_count: int,
    *,
    gap_mm: float = 4.0,
    columns: int = 2,
) -> list[tuple[float, float]]:
    """Compute centered (x_mm, y_mm) bottom-left trim coordinates on an A4 sheet."""
    if card_count < 1 or card_count > 8:
        raise ValueError("A4 sheet supports between 1 and 8 CR80 cards per page.")

    rows = (card_count + columns - 1) // columns
    grid_w = columns * CR80_WIDTH_MM + (columns - 1) * gap_mm
    grid_h = rows * CR80_HEIGHT_MM + (rows - 1) * gap_mm
    start_x = (A4_WIDTH_MM - grid_w) / 2.0
    start_y = (A4_HEIGHT_MM + grid_h) / 2.0 - CR80_HEIGHT_MM

    positions: list[tuple[float, float]] = []
    for idx in range(card_count):
        col = idx % columns
        row = idx // columns
        x_mm = start_x + col * (CR80_WIDTH_MM + gap_mm)
        y_mm = start_y - row * (CR80_HEIGHT_MM + gap_mm)
        positions.append((round(x_mm, 3), round(y_mm, 3)))
    return positions


def _draw_cut_marks(
    c: canvas.Canvas,
    x_mm: float,
    y_mm: float,
    mark_len_mm: float = 3.0,
) -> None:
    """Draw corner crop marks around a CR80 trim rectangle."""
    c.saveState()
    c.setStrokeColor(HexColor("#334155"))
    c.setLineWidth(0.35)
    x0, y0 = x_mm * mm, y_mm * mm
    x1, y1 = (x_mm + CR80_WIDTH_MM) * mm, (y_mm + CR80_HEIGHT_MM) * mm
    ml = mark_len_mm * mm

    for cx, dx in ((x0, -ml), (x1, ml)):
        for cy, dy in ((y0, -ml), (y1, ml)):
            c.line(cx, cy, cx + dx, cy)
            c.line(cx, cy, cx, cy + dy)
    c.restoreState()


def render_a4_sheet_pdf(
    cards: list[FaydaIdentityFields],
    *,
    mode: Literal["SAMPLE", "OFFICIAL"] = "SAMPLE",
    bleed_mm: float = 2.0,
    gap_mm: float = 4.0,
    include_cut_guides: bool = True,
    calibration: PrinterCalibration | None = None,
) -> bytes:
    """Render an A4 print-ready PDF imposing 1-8 CR80 cards in SAMPLE mode."""
    if mode == "OFFICIAL":
        raise NotImplementedError(
            "Official Fayda A4 imposition templates are pending approval."
        )

    cal = calibration or PrinterCalibration()
    positions = compute_a4_grid_positions(len(cards), gap_mm=gap_mm)

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle("Fayda A4 SAMPLE Print Sheet")

    c.saveState()
    c.translate(cal.offset_x_mm * mm, cal.offset_y_mm * mm)
    c.scale(cal.scale_x, cal.scale_y)

    for idx, (card, (x_mm, y_mm)) in enumerate(zip(cards, positions), start=1):
        if bleed_mm > 0:
            c.saveState()
            c.setStrokeColor(HexColor("#cbd5e1"))
            c.setDash(2, 2)
            c.setLineWidth(0.3)
            c.rect(
                (x_mm - bleed_mm) * mm,
                (y_mm - bleed_mm) * mm,
                (CR80_WIDTH_MM + 2 * bleed_mm) * mm,
                (CR80_HEIGHT_MM + 2 * bleed_mm) * mm,
            )
            c.restoreState()

        if include_cut_guides:
            _draw_cut_marks(c, x_mm, y_mm)

        c.saveState()
        c.setStrokeColor(HexColor("#64748b"))
        c.setLineWidth(0.5)
        c.rect(x_mm * mm, y_mm * mm, CR80_WIDTH_MM * mm, CR80_HEIGHT_MM * mm)

        c.setFillColor(Color(0.75, 0.25, 0.1, alpha=0.18))
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(
            (x_mm + CR80_WIDTH_MM / 2) * mm,
            (y_mm + CR80_HEIGHT_MM / 2) * mm,
            "SAMPLE - NOT AN OFFICIAL ID",
        )

        c.setFillColor(HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 7)
        c.drawString((x_mm + 4) * mm, (y_mm + CR80_HEIGHT_MM - 7) * mm, f"CARD #{idx} (SAMPLE)")
        c.setFont("Helvetica", 6.5)
        c.drawString((x_mm + 4) * mm, (y_mm + CR80_HEIGHT_MM - 14) * mm, card.english_name)
        c.drawString((x_mm + 4) * mm, (y_mm + CR80_HEIGHT_MM - 20) * mm, f"FCN: {card.fcn}")
        c.restoreState()

    c.restoreState()
    c.showPage()
    c.save()
    return buf.getvalue()
