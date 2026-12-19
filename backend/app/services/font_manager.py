"""Font discovery and ReportLab TrueType registration for Ethiopic and Latin text."""

from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ETHIOPIC_FONT_FAMILY = "NotoSansEthiopic"
ETHIOPIC_REGULAR_FILENAME = "NotoSansEthiopic-Regular.ttf"
FALLBACK_LATIN_FONT = "Helvetica"


def register_ethiopic_font(fonts_dir: str) -> tuple[bool, str]:
    """Attempt to register Noto Sans Ethiopic for ReportLab PDF embedding.

    Returns (loaded, font_name_to_use). Falls back to Helvetica if the TTF
    asset is not yet present in fonts_dir.
    """
    if ETHIOPIC_FONT_FAMILY in pdfmetrics.getRegisteredFontNames():
        return True, ETHIOPIC_FONT_FAMILY

    font_path = Path(fonts_dir) / ETHIOPIC_REGULAR_FILENAME
    if font_path.is_file():
        pdfmetrics.registerFont(TTFont(ETHIOPIC_FONT_FAMILY, str(font_path)))
        return True, ETHIOPIC_FONT_FAMILY

    return False, FALLBACK_LATIN_FONT
