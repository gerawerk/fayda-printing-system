"""SAMPLE-mode adapters for safe development/testing without official Fayda specs."""

from typing import Any

from app.adapters.base import (
    FaydaAssetAdapter,
    FaydaDocumentAdapter,
    FaydaTemplateAdapter,
)

SAMPLE_IDENTITY_PAYLOAD: dict[str, Any] = {
    "amharic_name": "ናሙና ተጠቃሚ አበበ",
    "english_name": "SAMPLE USER ABEBE",
    "ethiopian_dob": "1990-01-01",
    "gregorian_dob": "1997-09-11",
    "sex": "M",
    "phone_number": "+251911000000",
    "region": "Addis Ababa",
    "zone_or_subcity": "Bole",
    "woreda_or_kebele": "Woreda 03",
    "fcn": "0000-0000-0000-0000",
}


class SampleDocumentAdapter(FaydaDocumentAdapter):
    """Returns synthetic non-official SAMPLE data for UI and rendering tests."""

    def parse(self, raw_inspection: dict[str, Any]) -> dict[str, Any]:
        return {
            **SAMPLE_IDENTITY_PAYLOAD,
            "source_pages": len(raw_inspection.get("pages", [])),
            "mode": "SAMPLE",
        }


class SampleAssetAdapter(FaydaAssetAdapter):
    """Passes through portrait bytes unmodified in SAMPLE mode."""

    def process_portrait(self, image_bytes: bytes) -> bytes:
        return image_bytes


class SampleTemplateAdapter(FaydaTemplateAdapter):
    """Provides a non-official CR80 SAMPLE layout specification."""

    def get_layout_spec(self) -> dict[str, Any]:
        return {
            "mode": "SAMPLE",
            "watermark": "SAMPLE - NOT AN OFFICIAL ID",
            "card_width_mm": 85.6,
            "card_height_mm": 53.98,
            "target_dpi": 300,
        }
