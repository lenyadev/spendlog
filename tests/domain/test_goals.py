from datetime import UTC, date, datetime
from decimal import Decimal

from spendlog.domain import goals
from spendlog.models.savings_goal import GoalContribution


def contribution(amount: str, day: int) -> GoalContribution:
    return GoalContribution(
        amount=Decimal(amount),
        date=datetime(2026, 11, day, 12, tzinfo=UTC),
    )


# calculate_current_amount


def test_current_amount_empty():
    assert goals.calculate_current_amount([]) == Decimal("0")


def test_current_amount_positive():
    contributions = [contribution("100.00", 1), contribution("50.00", 2)]
    assert goals.calculate_current_amount(contributions) == Decimal("150.00")


def test_current_amount_negative():
    contributions = [contribution("100.00", 1), contribution("-30.00", 2)]
    assert goals.calculate_current_amount(contributions) == Decimal("70.00")


def test_current_amount_only_negative():
    contributions = [contribution("-10.00", 1)]
    assert goals.calculate_current_amount(contributions) == Decimal("-10.00")


# calculate_progress_percent


def test_progress_percent_half():
    assert goals.calculate_progress_percent(Decimal("50"), Decimal("100")) == Decimal(
        "50.00"
    )


def test_progress_percent_full():
    assert goals.calculate_progress_percent(Decimal("100"), Decimal("100")) == Decimal(
        "100.00"
    )


def test_progress_percent_over():
    assert goals.calculate_progress_percent(Decimal("150"), Decimal("100")) == Decimal(
        "150.00"
    )


def test_progress_percent_rounding():
    assert goals.calculate_progress_percent(Decimal("1"), Decimal("3")) == Decimal(
        "33.33"
    )


def test_progress_percent_zero_current():
    assert goals.calculate_progress_percent(Decimal("0"), Decimal("100")) == Decimal(
        "0.00"
    )


# calculate_average_rate


def test_average_rate_empty():
    assert goals.calculate_average_rate([], date(2026, 11, 10)) is None


def test_average_rate_one_contribution_today():
    today = date(2026, 11, 10)
    contributions = [contribution("100.00", 10)]
    assert goals.calculate_average_rate(contributions, today) == Decimal("100.00")


def test_average_rate_multiple_contributions():
    today = date(2026, 11, 10)
    contributions = [contribution("100.00", 1), contribution("100.00", 6)]
    assert goals.calculate_average_rate(contributions, today) == Decimal("20.00")


def test_average_rate_zero_total():
    today = date(2026, 11, 10)
    contributions = [contribution("100.00", 1), contribution("-100.00", 2)]
    assert goals.calculate_average_rate(contributions, today) is None


def test_average_rate_negative_total():
    today = date(2026, 11, 10)
    contributions = [contribution("-10.00", 1)]
    assert goals.calculate_average_rate(contributions, today) is None


# predict_completion_date


def test_predict_none_rate():
    assert (
        goals.predict_completion_date(
            Decimal("50"), Decimal("100"), None, date(2026, 11, 10)
        )
        is None
    )


def test_predict_zero_rate():
    assert (
        goals.predict_completion_date(
            Decimal("50"), Decimal("100"), Decimal("0"), date(2026, 11, 10)
        )
        is None
    )


def test_predict_negative_rate():
    assert (
        goals.predict_completion_date(
            Decimal("50"), Decimal("100"), Decimal("-5"), date(2026, 11, 10)
        )
        is None
    )


def test_predict_already_achieved():
    assert (
        goals.predict_completion_date(
            Decimal("100"), Decimal("100"), Decimal("10"), date(2026, 11, 10)
        )
        is None
    )


def test_predict_over_achieved():
    assert (
        goals.predict_completion_date(
            Decimal("150"), Decimal("100"), Decimal("10"), date(2026, 11, 10)
        )
        is None
    )


def test_predict_regular():
    result = goals.predict_completion_date(
        Decimal("50"), Decimal("100"), Decimal("5"), date(2026, 11, 10)
    )
    assert result == date(2026, 11, 20)


def test_predict_rounds_up():
    result = goals.predict_completion_date(
        Decimal("50"), Decimal("100"), Decimal("7"), date(2026, 11, 10)
    )
    assert result == date(2026, 11, 18)


# determine_status


def test_status_active():
    assert (
        goals.determine_status(Decimal("50"), Decimal("100")) == goals.GoalStatus.ACTIVE
    )


def test_status_achieved_exact():
    assert (
        goals.determine_status(Decimal("100"), Decimal("100"))
        == goals.GoalStatus.ACHIEVED
    )


def test_status_achieved_over():
    assert (
        goals.determine_status(Decimal("150"), Decimal("100"))
        == goals.GoalStatus.ACHIEVED
    )
