"""Ethiopian <-> Gregorian date conversion API endpoints."""

from fastapi import APIRouter, HTTPException

from app.schemas.dates import (
    DateConversionResponse,
    EthiopianToGregorianRequest,
    GregorianToEthiopianRequest,
)
from app.services.date_converter import (
    build_ethiopian_date,
    ethiopian_to_gregorian,
    format_gregorian_date,
    gregorian_to_ethiopian,
)

router = APIRouter(prefix="/dates", tags=["Dates"])


@router.post(
    "/to-ethiopian",
    response_model=DateConversionResponse,
    summary="Convert Gregorian date to Ethiopian date",
)
def convert_to_ethiopian(payload: GregorianToEthiopianRequest) -> DateConversionResponse:
    """Convert a Gregorian date into Ethiopian calendar with Amharic/English formatting."""
    et = gregorian_to_ethiopian(payload.gregorian_date)
    return DateConversionResponse(
        gregorian_date=payload.gregorian_date,
        gregorian_formatted=format_gregorian_date(payload.gregorian_date),
        ethiopian_date=et,
    )


@router.post(
    "/to-gregorian",
    response_model=DateConversionResponse,
    summary="Convert Ethiopian date to Gregorian date",
)
def convert_to_gregorian(payload: EthiopianToGregorianRequest) -> DateConversionResponse:
    """Convert an Ethiopian calendar date into Gregorian calendar."""
    try:
        et = build_ethiopian_date(payload.year, payload.month, payload.day)
        g_date = ethiopian_to_gregorian(payload.year, payload.month, payload.day)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail={"code": "INVALID_ETHIOPIAN_DATE", "message": str(exc)},
        ) from exc

    return DateConversionResponse(
        gregorian_date=g_date,
        gregorian_formatted=format_gregorian_date(g_date),
        ethiopian_date=et,
    )
