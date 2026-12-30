from datetime import date

from spendlog.domain.recurring import (
    RecurringFrequency,
    advance_due_date,
    next_occurrence,
)

# advance_due_date — weekly


def test_advance_weekly():
    assert advance_due_date(date(2026, 11, 5), RecurringFrequency.WEEKLY, None) == date(
        2026, 11, 12
    )


# advance_due_date — monthly


def test_advance_monthly_normal():
    assert advance_due_date(date(2026, 11, 5), RecurringFrequency.MONTHLY, 5) == date(
        2026, 12, 5
    )


def test_advance_monthly_december_to_january():
    assert advance_due_date(date(2026, 12, 15), RecurringFrequency.MONTHLY, 15) == date(
        2027, 1, 15
    )


def test_advance_monthly_31_to_february():
    assert advance_due_date(date(2027, 1, 31), RecurringFrequency.MONTHLY, 31) == date(
        2027, 2, 28
    )


def test_advance_monthly_31_to_february_leap():
    assert advance_due_date(date(2028, 1, 31), RecurringFrequency.MONTHLY, 31) == date(
        2028, 2, 29
    )


def test_advance_monthly_sticky_after_short_month():
    # Из 28 февраля (после 31 января) — обратно на 31 марта, не 28
    assert advance_due_date(date(2027, 2, 28), RecurringFrequency.MONTHLY, 31) == date(
        2027, 3, 31
    )


def test_advance_monthly_sticky_after_february_leap():
    assert advance_due_date(date(2028, 2, 29), RecurringFrequency.MONTHLY, 31) == date(
        2028, 3, 31
    )


def test_advance_monthly_without_day_of_month_uses_current():
    assert advance_due_date(
        date(2026, 11, 15), RecurringFrequency.MONTHLY, None
    ) == date(2026, 12, 15)


# advance_due_date — yearly


def test_advance_yearly():
    assert advance_due_date(date(2026, 11, 5), RecurringFrequency.YEARLY, 5) == date(
        2027, 11, 5
    )


def test_advance_yearly_leap_day():
    assert advance_due_date(date(2028, 2, 29), RecurringFrequency.YEARLY, 29) == date(
        2029, 2, 28
    )


# next_occurrence — weekly


def test_next_occurrence_weekly_same_day():
    # reference_due — понедельник, today — тот же понедельник
    assert next_occurrence(
        date(2026, 11, 2),
        date(2026, 11, 2),
        RecurringFrequency.WEEKLY,
        None,
    ) == date(2026, 11, 2)


def test_next_occurrence_weekly_future():
    # reference_due — понедельник, today — пятница
    assert next_occurrence(
        date(2026, 11, 6),
        date(2026, 11, 2),
        RecurringFrequency.WEEKLY,
        None,
    ) == date(2026, 11, 9)


def test_next_occurrence_weekly_past_reference():
    # today — понедельник, reference_due — прошлый понедельник
    assert next_occurrence(
        date(2026, 11, 9),
        date(2026, 11, 2),
        RecurringFrequency.WEEKLY,
        None,
    ) == date(2026, 11, 9)


# next_occurrence — monthly


def test_next_occurrence_monthly_same_month():
    assert next_occurrence(
        date(2026, 11, 5),
        date(2026, 11, 10),
        RecurringFrequency.MONTHLY,
        10,
    ) == date(2026, 11, 10)


def test_next_occurrence_monthly_same_day():
    assert next_occurrence(
        date(2026, 11, 10),
        date(2026, 11, 10),
        RecurringFrequency.MONTHLY,
        10,
    ) == date(2026, 11, 10)


def test_next_occurrence_monthly_past_moves_next_month():
    assert next_occurrence(
        date(2026, 11, 15),
        date(2026, 11, 10),
        RecurringFrequency.MONTHLY,
        10,
    ) == date(2026, 12, 10)


def test_next_occurrence_monthly_many_months_past():
    assert next_occurrence(
        date(2026, 11, 15),
        date(2026, 1, 10),
        RecurringFrequency.MONTHLY,
        10,
    ) == date(2026, 12, 10)


def test_next_occurrence_monthly_sticky_31():
    # today — 28 февраля, reference — 31 января, day_of_month = 31
    assert next_occurrence(
        date(2027, 2, 28),
        date(2027, 1, 31),
        RecurringFrequency.MONTHLY,
        31,
    ) == date(2027, 3, 31)


# next_occurrence — yearly


def test_next_occurrence_yearly_same_year():
    assert next_occurrence(
        date(2026, 6, 1),
        date(2026, 11, 5),
        RecurringFrequency.YEARLY,
        5,
    ) == date(2026, 11, 5)


def test_next_occurrence_yearly_past_moves_next_year():
    assert next_occurrence(
        date(2026, 12, 1),
        date(2026, 11, 5),
        RecurringFrequency.YEARLY,
        5,
    ) == date(2027, 11, 5)


def test_next_occurrence_yearly_many_years_past():
    assert next_occurrence(
        date(2026, 12, 1),
        date(2020, 11, 5),
        RecurringFrequency.YEARLY,
        5,
    ) == date(2027, 11, 5)
