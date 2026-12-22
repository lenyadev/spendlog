from datetime import UTC, date, datetime, time
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from spendlog import budget

# ---------- month_bounds ----------


def test_month_bounds_regular_month():
    start, end = budget.month_bounds(date(2024, 1, 15))
    assert start == datetime(2024, 1, 1, tzinfo=UTC)
    assert end == datetime(2024, 2, 1, tzinfo=UTC)


def test_month_bounds_30_day_month():
    start, end = budget.month_bounds(date(2024, 4, 10))
    assert start == datetime(2024, 4, 1, tzinfo=UTC)
    assert end == datetime(2024, 5, 1, tzinfo=UTC)


def test_month_bounds_december_rolls_to_next_year():
    start, end = budget.month_bounds(date(2024, 12, 15))
    assert start == datetime(2024, 12, 1, tzinfo=UTC)
    assert end == datetime(2025, 1, 1, tzinfo=UTC)


def test_month_bounds_february_non_leap():
    start, end = budget.month_bounds(date(2023, 2, 15))
    assert start == datetime(2023, 2, 1, tzinfo=UTC)
    assert end == datetime(2023, 3, 1, tzinfo=UTC)


def test_month_bounds_february_leap():
    start, end = budget.month_bounds(date(2024, 2, 29))
    assert start == datetime(2024, 2, 1, tzinfo=UTC)
    assert end == datetime(2024, 3, 1, tzinfo=UTC)


def test_month_bounds_first_day():
    start, end = budget.month_bounds(date(2024, 6, 1))
    assert start == datetime(2024, 6, 1, tzinfo=UTC)
    assert end == datetime(2024, 7, 1, tzinfo=UTC)


def test_month_bounds_last_day():
    start, end = budget.month_bounds(date(2024, 6, 30))
    assert start == datetime(2024, 6, 1, tzinfo=UTC)
    assert end == datetime(2024, 7, 1, tzinfo=UTC)


def test_month_bounds_returns_utc():
    start, end = budget.month_bounds(date(2024, 6, 15))
    assert start.tzinfo is UTC
    assert end.tzinfo is UTC


def test_month_bounds_start_at_midnight():
    start, _ = budget.month_bounds(date(2024, 6, 15))
    assert start.time() == time.min


def test_month_bounds_end_equals_next_month_start():
    _, end_jan = budget.month_bounds(date(2024, 1, 20))
    start_feb, _ = budget.month_bounds(date(2024, 2, 5))
    assert end_jan == start_feb


# ---------- calc_usage ----------


def test_calc_usage_none_limit():
    remaining, percent = budget.calc_usage(None, Decimal("50"))
    assert remaining is None
    assert percent is None


def test_calc_usage_none_limit_zero_spent():
    remaining, percent = budget.calc_usage(None, Decimal("0"))
    assert remaining is None
    assert percent is None


def test_calc_usage_typical():
    remaining, percent = budget.calc_usage(Decimal("100"), Decimal("25"))
    assert remaining == Decimal("75")
    assert percent == Decimal("25.00")


def test_calc_usage_zero_spent():
    remaining, percent = budget.calc_usage(Decimal("100"), Decimal("0"))
    assert remaining == Decimal("100")
    assert percent == Decimal("0.00")


def test_calc_usage_full():
    remaining, percent = budget.calc_usage(Decimal("100"), Decimal("100"))
    assert remaining == Decimal("0")
    assert percent == Decimal("100.00")


def test_calc_usage_over_budget():
    remaining, percent = budget.calc_usage(Decimal("100"), Decimal("150"))
    assert remaining == Decimal("-50")
    assert percent == Decimal("150.00")


def test_calc_usage_percent_rounds_down():
    remaining, percent = budget.calc_usage(Decimal("3"), Decimal("1"))
    assert remaining == Decimal("2")
    assert percent == Decimal("33.33")


def test_calc_usage_percent_rounds_up():
    remaining, percent = budget.calc_usage(Decimal("3"), Decimal("2"))
    assert remaining == Decimal("1")
    assert percent == Decimal("66.67")


def test_calc_usage_decimal_values():
    remaining, percent = budget.calc_usage(Decimal("10.50"), Decimal("3.25"))
    assert remaining == Decimal("7.25")
    assert percent == Decimal("30.95")


def test_calc_usage_percent_has_two_places():
    _, percent = budget.calc_usage(Decimal("7"), Decimal("1"))
    assert percent is not None
    assert percent == Decimal("14.29")
    assert percent.as_tuple().exponent == -2


def test_calc_usage_zero_limit_raises():
    with pytest.raises(ZeroDivisionError):
        budget.calc_usage(Decimal("0"), Decimal("10"))


# ---------- period_bounds ----------

MSK = ZoneInfo("Europe/Moscow")


def _local_midnight_utc(year: int, month: int, day: int, tz: ZoneInfo) -> datetime:
    """Полночь указанной даты в локальной зоне, пересчитанная в UTC."""
    return datetime.combine(date(year, month, day), time.min, tzinfo=tz).astimezone(UTC)


def test_period_bounds_day_1_matches_month_bounds():
    start_custom, end_custom = budget.period_bounds(
        1, now=datetime(2024, 6, 15, tzinfo=UTC)
    )
    start_month, end_month = budget.month_bounds(date(2024, 6, 15))
    assert start_custom == start_month
    assert end_custom == end_month


def test_period_bounds_mid_month_anchor():
    start, end = budget.period_bounds(15, now=datetime(2024, 1, 20, 10, 30, tzinfo=UTC))
    assert start == datetime(2024, 1, 15, tzinfo=UTC)
    assert end == datetime(2024, 2, 15, tzinfo=UTC)


def test_period_bounds_before_anchor_uses_previous_month():
    start, end = budget.period_bounds(15, now=datetime(2024, 1, 5, 8, 0, tzinfo=UTC))
    assert start == datetime(2023, 12, 15, tzinfo=UTC)
    assert end == datetime(2024, 1, 15, tzinfo=UTC)


def test_period_bounds_december_end_rolls_to_next_year():
    start, end = budget.period_bounds(15, now=datetime(2024, 12, 20, 12, 0, tzinfo=UTC))
    assert start == datetime(2024, 12, 15, tzinfo=UTC)
    assert end == datetime(2025, 1, 15, tzinfo=UTC)


def test_period_bounds_day_28_march_after_non_leap_february():
    start, end = budget.period_bounds(28, now=datetime(2023, 3, 1, 12, 0, tzinfo=UTC))
    assert start == datetime(2023, 2, 28, tzinfo=UTC)
    assert end == datetime(2023, 3, 28, tzinfo=UTC)


def test_period_bounds_day_28_february_before_anchor():
    start, end = budget.period_bounds(28, now=datetime(2024, 2, 5, 9, 0, tzinfo=UTC))
    assert start == datetime(2024, 1, 28, tzinfo=UTC)
    assert end == datetime(2024, 2, 28, tzinfo=UTC)


def test_period_bounds_start_inclusive():
    now = datetime(2024, 1, 15, 0, 0, 0, tzinfo=UTC)
    start, end = budget.period_bounds(15, now=now)
    assert start == now
    assert end == datetime(2024, 2, 15, tzinfo=UTC)


def test_period_bounds_last_moment_before_start_is_previous_period():
    now = datetime(2024, 1, 14, 23, 59, 59, 999999, tzinfo=UTC)
    start, end = budget.period_bounds(15, now=now)
    assert start == datetime(2023, 12, 15, tzinfo=UTC)
    assert end == datetime(2024, 1, 15, tzinfo=UTC)


def test_period_bounds_contiguity():
    _, end_jan = budget.period_bounds(15, now=datetime(2024, 1, 20, tzinfo=UTC))
    start_feb, _ = budget.period_bounds(15, now=datetime(2024, 2, 20, tzinfo=UTC))
    assert end_jan == start_feb


@pytest.mark.parametrize("day", [0, -1, 29, 30, 31])
def test_period_bounds_invalid_day_raises(day: int):
    with pytest.raises(ValueError):
        budget.period_bounds(day, now=datetime(2024, 6, 15, tzinfo=UTC))


def test_period_bounds_returns_utc():
    start, end = budget.period_bounds(15, now=datetime(2024, 6, 20, tzinfo=UTC))
    assert start.tzinfo is UTC
    assert end.tzinfo is UTC


def test_period_bounds_local_date_before_anchor():
    # 14.01 23:30 MSK — локальная дата ещё 14-е, хотя в UTC уже 20:30 того же дня
    now = datetime(2024, 1, 14, 23, 30, tzinfo=MSK)
    start, end = budget.period_bounds(15, now=now, tz=MSK)
    assert start == _local_midnight_utc(2023, 12, 15, MSK)
    assert end == _local_midnight_utc(2024, 1, 15, MSK)


def test_period_bounds_local_date_on_anchor_day():
    # 15.01 02:00 MSK — локальная дата уже 15-е, хотя в UTC ещё 14.01 23:00
    now = datetime(2024, 1, 15, 2, 0, tzinfo=MSK)
    start, end = budget.period_bounds(15, now=now, tz=MSK)
    assert start == _local_midnight_utc(2024, 1, 15, MSK)
    assert end == _local_midnight_utc(2024, 2, 15, MSK)
    # контроль пересчёта: полночь 15.01 MSK — это 14.01 21:00 UTC
    assert start == datetime(2024, 1, 14, 21, 0, tzinfo=UTC)


def test_period_bounds_start_before_end():
    cases = [
        (15, datetime(2024, 1, 20, tzinfo=UTC)),
        (15, datetime(2024, 1, 5, tzinfo=UTC)),
        (28, datetime(2023, 3, 1, tzinfo=UTC)),
        (28, datetime(2024, 2, 5, tzinfo=UTC)),
        (1, datetime(2024, 2, 29, tzinfo=UTC)),
    ]
    for day, now in cases:
        start, end = budget.period_bounds(day, now=now)
        assert start < end
        assert 28 <= (end - start).days <= 31


@pytest.mark.parametrize(
    ("day", "now"),
    [
        (1, datetime(2024, 6, 1, tzinfo=UTC)),  # ровно старт
        (
            1,
            datetime(2024, 6, 30, 23, 59, 59, 999999, tzinfo=UTC),
        ),  # ровно перед концом
        (15, datetime(2024, 1, 15, 0, 0, tzinfo=UTC)),  # ровно старт якорного дня
        (15, datetime(2024, 1, 20, 12, 0, tzinfo=UTC)),  # середина периода
        (
            15,
            datetime(2024, 2, 15, 0, 0, tzinfo=UTC),
        ),  # ровно конец — попадает в следующий
        (28, datetime(2023, 3, 1, 12, 0, tzinfo=UTC)),
        (7, datetime(2024, 3, 15, 9, 30, tzinfo=UTC)),
        (15, datetime(2024, 1, 15, 2, 0, tzinfo=MSK)),  # локальная дата = якорный день
    ],
)
def test_period_bounds_contains_now(day: int, now: datetime):
    start, end = budget.period_bounds(day, now=now)
    assert start <= now < end


@pytest.mark.parametrize(
    ("now", "tz", "expected_start", "expected_end"),
    [
        (
            datetime(2026, 3, 18, 15, 30, tzinfo=UTC),
            UTC,
            datetime(2026, 3, 16, 0, 0, tzinfo=UTC),
            datetime(2026, 3, 23, 0, 0, tzinfo=UTC),
        ),
        (
            datetime(2026, 3, 22, 23, 59, tzinfo=UTC),
            UTC,
            datetime(2026, 3, 16, 0, 0, tzinfo=UTC),
            datetime(2026, 3, 23, 0, 0, tzinfo=UTC),
        ),
        (
            datetime(2026, 3, 18, 15, 30, tzinfo=MSK),
            MSK,
            datetime(2026, 3, 15, 21, 0, tzinfo=UTC),
            datetime(2026, 3, 22, 21, 0, tzinfo=UTC),
        ),
    ],
)
def test_week_bounds(now, tz, expected_start, expected_end):
    start, end = budget.week_bounds(now, tz)
    assert start == expected_start
    assert end == expected_end


@pytest.mark.parametrize(
    ("start_date", "end_date", "expected_start", "expected_end"),
    [
        (
            date(2026, 5, 10),
            date(2026, 5, 10),
            datetime(2026, 5, 10, 0, 0, tzinfo=UTC),
            datetime(2026, 5, 11, 0, 0, tzinfo=UTC),
        ),
        (
            date(2026, 5, 10),
            date(2026, 5, 15),
            datetime(2026, 5, 10, 0, 0, tzinfo=UTC),
            datetime(2026, 5, 16, 0, 0, tzinfo=UTC),
        ),
    ],
)
def test_custom_bounds(start_date, end_date, expected_start, expected_end):
    assert budget.custom_bounds(start_date, end_date) == (expected_start, expected_end)


def test_custom_bounds_invalid():
    with pytest.raises(ValueError):
        budget.custom_bounds(date(2026, 5, 15), date(2026, 5, 10))


@pytest.mark.parametrize(
    ("period_type", "start", "day", "expected"),
    [
        (
            "week",
            datetime(2026, 3, 16, 0, 0, tzinfo=UTC),
            1,
            (
                datetime(2026, 3, 9, 0, 0, tzinfo=UTC),
                datetime(2026, 3, 16, 0, 0, tzinfo=UTC),
            ),
        ),
        (
            "month",
            datetime(2026, 1, 15, 0, 0, tzinfo=UTC),
            15,
            (
                datetime(2025, 12, 15, 0, 0, tzinfo=UTC),
                datetime(2026, 1, 15, 0, 0, tzinfo=UTC),
            ),
        ),
        ("custom", datetime(2026, 3, 16, 0, 0, tzinfo=UTC), 1, None),
    ],
)
def test_previous_period_bounds(period_type, start, day, expected):
    assert budget.previous_period_bounds(period_type, start, day, UTC) == expected


@pytest.mark.parametrize(
    ("prev_limit", "prev_spent", "rollover", "expected"),
    [
        (Decimal("1000.00"), Decimal("750.00"), True, Decimal("250.00")),
        (Decimal("1000.00"), Decimal("1200.00"), True, Decimal("0.00")),
        (Decimal("1000.00"), Decimal("500.00"), False, Decimal("0.00")),
    ],
)
def test_calculate_rollover(prev_limit, prev_spent, rollover, expected):
    assert budget.calculate_rollover(prev_limit, prev_spent, rollover) == expected


@pytest.mark.parametrize(
    ("limit", "spent", "carryover", "expected_remaining", "expected_percent"),
    [
        (
            Decimal("1000.00"),
            Decimal("250.00"),
            Decimal("0.00"),
            Decimal("750.00"),
            Decimal("25.00"),
        ),
        (
            Decimal("1000.00"),
            Decimal("600.00"),
            Decimal("200.00"),
            Decimal("600.00"),
            Decimal("50.00"),
        ),
    ],
)
def test_calc_usage_with_carryover(
    limit, spent, carryover, expected_remaining, expected_percent
):
    assert budget.calc_usage(limit, spent, carryover=carryover) == (
        expected_remaining,
        expected_percent,
    )
