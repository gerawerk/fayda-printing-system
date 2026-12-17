"""Stub adapters for OFFICIAL Fayda mode (pending approved specifications)."""

from typing import Any

from app.adapters.base import (
    FaydaAssetAdapter,
    FaydaDocumentAdapter,
    FaydaTemplateAdapter,
)

PENDING_MSG = (
    "Official Fayda specification and approved templates are pending authorization."
)


class OfficialDocumentAdapter(FaydaDocumentAdapter):
    """Placeholder until official e-Fayda PDF field-mapping spec is approved."""

    def parse(self, raw_inspection: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError(PENDING_MSG)


class OfficialAssetAdapter(FaydaAssetAdapter):
    """Placeholder until official portrait/QR processing spec is approved."""

    def process_portrait(self, image_bytes: bytes) -> bytes:
        raise NotImplementedError(PENDING_MSG)


class OfficialTemplateAdapter(FaydaTemplateAdapter):
    """Placeholder until official CR80 template assets and coordinates are approved."""

    def get_layout_spec(self) -> dict[str, Any]:
        raise NotImplementedError(PENDING_MSG)
