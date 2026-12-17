"""Domain-specific exceptions for PDF validation and inspection."""


class PdfValidationError(Exception):
    """Raised when an uploaded file fails security or structural PDF validation."""

    def __init__(self, code: str, message: str, status_code: int = 400) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)
