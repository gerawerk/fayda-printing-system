"""Unit tests for Ethiopian <-> Gregorian date conversion and edge cases."""

from datetime import date, timedelta

import pytest

from app.services.date_converter import (
    ETHIOPIAN_MONTHS_AM,
    ETHIOPIAN_MONTHS_EN,
    calculate_configurable_expiry,
    days_in_ethiopian_month,
    ethiopian_to_gregorian,
    gregorian_to_ethiopian,
    is_ethiopian_leap_year,
)


def test_month_name_lists_have_13_months() -> None:
    assert len(ETHIOPIAN_MONTHS_EN) == 13
    assert len(ETHIOPIAN_MONTHS_AM) == 13
    assert ETHIOPIAN_MONTHS_EN[0] == "Meskerem"
    assert ETHIOPIAN_MONTHS_EN[12] == "Pagume"
    assert ETHIOPIAN_MONTHS_AM[0] == "መስከረም"
    assert ETHIOPIAN_MONTHS_AM[12] == "ጳጉሜን"


def test_ethiopian_leap_year_and_pagume_days() -> None:
    assert is_ethiopian_leap_year(2015) is True
    assert days_in_ethiopian_month(2015, 13) == 6
    assert is_ethiopian_leap_year(2016) is False
    assert days_in_ethiopian_month(2016, 13) == 5
    assert days_in_ethiopian_month(2016, 1) == 30


@pytest.mark.parametrize(
    ("g_date", "expected_et"),
    [
        (date(2023, 9, 11), (2015, 13, 6)),  # Pagume 6 in leap year
        (date(2023, 9, 12), (2016, 1, 1)),   # Meskerem 1 after leap Pagume
        (date(2024, 2, 29), (2016, 6, 21)),  # Gregorian leap day
        (date(2024, 9, 10), (2016, 13, 5)),  # Pagume 5 in non-leap year
        (date(2024, 9, 11), (2017, 1, 1)),   # Meskerem 1 in Gregorian leap year
        (date(2026, 9, 11), (2019, 1, 1)),
        (date(2027, 9, 11), (2019, 13, 6)),
        (date(2027, 9, 12), (2020, 1, 1)),
    ],
)
def test_boundary_date_conversions(
    g_date: date,
    expected_et: tuple[int, int, int],
) -> None:
    et = gregorian_to_ethiopian(g_date)
    assert (et.year, et.month, et.day) == expected_et
    assert ethiopian_to_gregorian(*expected_et) == g_date


def test_continuous_roundtrip_across_leap_cycle() -> None:
    start = date(2022, 1, 1)
    for offset in range(1500):
        current = start + timedelta(days=offset)
        et = gregorian_to_ethiopian(current)
        back = ethiopian_to_gregorian(et.year, et.month, et.day)
        assert back == current


def test_invalid_ethiopian_dates_raise_value_error() -> None:
    with pytest.raises(ValueError):
        ethiopian_to_gregorian(2016, 13, 6)  # 2016 is not a leap year
    with pytest.raises(ValueError):
        ethiopian_to_gregorian(2016, 14, 1)
    with pytest.raises(ValueError):
        ethiopian_to_gregorian(2016, 1, 31)


def test_configurable_expiry_hook() -> None:
    assert calculate_configurable_expiry(date(2024, 9, 11), None) is None
    assert calculate_configurable_expiry(date(2024, 2, 29), 5) == date(2029, 2, 28)
    assert calculate_configurable_expiry(date(2024, 9, 11), 10) == date(2034, 9, 11)
