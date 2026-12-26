import calendar
from datetime import date, timedelta
from enum import StrEnum


class RecurringFrequency(StrEnum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


def _clamp_day(year: int, month: int, day: int) -> date:
    return date(year, month, min(day, calendar.monthrange(year, month)[1]))


def _next_month(year: int, month: int) -> tuple[int, int]:
    return (year + 1, 1) if month == 12 else (year, month + 1)


def advance_due_date(
    current: date,
    frequency: RecurringFrequency,
    day_of_month: int | None,
) -> date:
    if frequency == RecurringFrequency.WEEKLY:
        return current + timedelta(days=7)
    day = day_of_month or current.day
    if frequency == RecurringFrequency.MONTHLY:
        year, month = _next_month(current.year, current.month)
        return _clamp_day(year, month, day)
    return _clamp_day(current.year + 1, current.month, day)


def _day_exists(year: int, month: int, day: int) -> bool:
    return day <= calendar.monthrange(year, month)[1]


def next_occurrence(
    today: date,
    reference_due: date,
    frequency: RecurringFrequency,
    day_of_month: int | None,
) -> date:
    if frequency == RecurringFrequency.WEEKLY:
        days_ahead = (reference_due.weekday() - today.weekday()) % 7
        return today + timedelta(days=days_ahead)

    day = day_of_month or reference_due.day
    current = reference_due
    while current < today or (
        current == today and not _day_exists(current.year, current.month, day)
    ):
        current = advance_due_date(current, frequency, day)
    return current
