from datetime import date

from pydantic import BaseModel, Field


class EthiopianDate(BaseModel):
    """Structured Ethiopian calendar date (13-month calendar)."""

    year: int = Field(ge=1, le=9999)
    month: int = Field(ge=1, le=13)
    day: int = Field(ge=1, le=30)
    month_name_en: str
    month_name_am: str
    formatted_iso: str = Field(description="YYYY-MM-DD in Ethiopian calendar.")
    formatted_en: str = Field(description="Readable English format, e.g. 'Meskerem 1, 2017'.")
    formatted_am: str = Field(description="Readable Amharic format, e.g. 'መስከረም 1, 2017'.")


class GregorianToEthiopianRequest(BaseModel):
    """Request payload for Gregorian to Ethiopian date conversion."""

    gregorian_date: date


class EthiopianToGregorianRequest(BaseModel):
    """Request payload for Ethiopian to Gregorian date conversion."""

    year: int = Field(ge=1, le=9999)
    month: int = Field(ge=1, le=13)
    day: int = Field(ge=1, le=30)


class DateConversionResponse(BaseModel):
    """Bidirectional date conversion result."""

    gregorian_date: date
    gregorian_formatted: str
    ethiopian_date: EthiopianDate
