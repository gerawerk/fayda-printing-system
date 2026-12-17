"""Ethiopian <-> Gregorian calendar conversion and formatting utilities."""

from datetime import date

from app.schemas.dates import EthiopianDate

ETHIOPIC_EPOCH = 1723856

ETHIOPIAN_MONTHS_EN: tuple[str, ...] = (
    "Meskerem",
    "Tikimt",
    "Hidar",
    "Tahsas",
    "Tir",
    "Yekatit",
    "Megabit",
    "Miazia",
    "Ginbot",
    "Sene",
    "Hamle",
    "Nehase",
    "Pagume",
)

ETHIOPIAN_MONTHS_AM: tuple[str, ...] = (
    "መስከረም",
    "ጥቅምት",
    "ኅዳር",
    "ታኅሣሥ",
    "ጥር",
    "የካቲት",
    "መጋቢት",
    "ሚያዝያ",
    "ግንቦት",
    "ሰኔ",
    "ሐምሌ",
    "ነሐሴ",
    "ጳጉሜን",
)


def is_ethiopian_leap_year(year: int) -> bool:
    """Return True if the Ethiopian year is a leap year (Pagume has 6 days)."""
    return year % 4 == 3


def days_in_ethiopian_month(year: int, month: int) -> int:
    """Return the number of days in a given Ethiopian month (1..13)."""
    if month < 1 or month > 13:
        raise ValueError(f"Ethiopian month must be between 1 and 13, got {month}.")
    if month <= 12:
        return 30
    return 6 if is_ethiopian_leap_year(year) else 5


def _validate_ethiopian_date(year: int, month: int, day: int) -> None:
    if year < 1 or year > 9999:
        raise ValueError(f"Ethiopian year must be between 1 and 9999, got {year}.")
    max_day = days_in_ethiopian_month(year, month)
    if day < 1 or day > max_day:
        raise ValueError(
            f"Invalid day {day} for Ethiopian {year:04d}-{month:02d} (max {max_day})."
        )


def _gregorian_to_jdn(g_date: date) -> int:
    a = (14 - g_date.month) // 12
    y = g_date.year + 4800 - a
    m = g_date.month + 12 * a - 3
    return (
        g_date.day
        + (153 * m + 2) // 5
        + 365 * y
        + y // 4
        - y // 100
        + y // 400
        - 32045
    )


def _jdn_to_gregorian(jdn: int) -> date:
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + (m // 10)
    return date(year, month, day)


def _ethiopic_to_jdn(year: int, month: int, day: int) -> int:
    _validate_ethiopian_date(year, month, day)
    return (ETHIOPIC_EPOCH + 365) + 365 * (year - 1) + (year // 4) + 30 * month + day - 31


def _jdn_to_ethiopic(jdn: int) -> tuple[int, int, int]:
    r = (jdn - ETHIOPIC_EPOCH) % 1461
    n = (r % 365) + 365 * (r // 1460)
    year = 4 * ((jdn - ETHIOPIC_EPOCH) // 1461) + (r // 365) - (r // 1460)
    month = (n // 30) + 1
    day = (n % 30) + 1
    return year, month, day


def build_ethiopian_date(year: int, month: int, day: int) -> EthiopianDate:
    """Validate and construct a formatted EthiopianDate model."""
    _validate_ethiopian_date(year, month, day)
    month_en = ETHIOPIAN_MONTHS_EN[month - 1]
    month_am = ETHIOPIAN_MONTHS_AM[month - 1]
    return EthiopianDate(
        year=year,
        month=month,
        day=day,
        month_name_en=month_en,
        month_name_am=month_am,
        formatted_iso=f"{year:04d}-{month:02d}-{day:02d}",
        formatted_en=f"{month_en} {day}, {year}",
        formatted_am=f"{month_am} {day}, {year}",
    )


def gregorian_to_ethiopian(g_date: date) -> EthiopianDate:
    """Convert a Gregorian date to an EthiopianDate."""
    jdn = _gregorian_to_jdn(g_date)
    year, month, day = _jdn_to_ethiopic(jdn)
    return build_ethiopian_date(year, month, day)


def ethiopian_to_gregorian(year: int, month: int, day: int) -> date:
    """Convert an Ethiopian calendar date to a Gregorian date."""
    jdn = _ethiopic_to_jdn(year, month, day)
    return _jdn_to_gregorian(jdn)


def format_gregorian_date(g_date: date) -> str:
    """Format a Gregorian date consistently as 'YYYY-MM-DD'."""
    return g_date.isoformat()


def calculate_configurable_expiry(
    issue_date: date,
    validity_years: int | None = None,
) -> date | None:
    """Configurable expiration hook.

    Returns None when no official Fayda validity rule is configured.
    Handles Feb 29 issue dates by clamping to Feb 28 in non-leap target years.
    """
    if validity_years is None:
        return None
    if validity_years < 1:
        raise ValueError("validity_years must be at least 1 when provided.")
    target_year = issue_date.year + validity_years
    try:
        return issue_date.replace(year=target_year)
    except ValueError:
        return date(target_year, 2, 28)
