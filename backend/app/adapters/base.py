"""Adapter interfaces for official Fayda specifications (pending approval)."""

from abc import ABC, abstractmethod
from typing import Any


class FaydaDocumentAdapter(ABC):
    """Interface for extracting structured identity fields from an e-Fayda PDF.

    STATUS: Pending official Fayda document specification.
    """

    @abstractmethod
    def parse(self, raw_inspection: dict[str, Any]) -> dict[str, Any]:
        """Map generic PDF inspection output to Fayda fields."""


class FaydaAssetAdapter(ABC):
    """Interface for authorized portrait and QR asset handling.

    STATUS: Pending official Fayda asset & QR specification.
    """

    @abstractmethod
    def process_portrait(self, image_bytes: bytes) -> bytes:
        """Process or validate portrait image bytes without unauthorized alteration."""


class FaydaTemplateAdapter(ABC):
    """Interface for approved CR80 front/back template coordinates and layers.

    STATUS: Pending official Fayda template specification.
    """

    @abstractmethod
    def get_layout_spec(self) -> dict[str, Any]:
        """Return approved CR80 layout specification."""
