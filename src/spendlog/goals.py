from datetime import date, timedelta
from decimal import Decimal
from enum import StrEnum
from math import ceil

from spendlog.models.savings_goal import GoalContribution


class GoalStatus(StrEnum):
    ACTIVE = "active"
    ACHIEVED = "achieved"


def calculate_current_amount(contributions: list[GoalContribution]) -> Decimal:
    return sum((c.amount for c in contributions), Decimal("0.00"))


def calculate_progress_percent(current: Decimal, target: Decimal) -> Decimal:
    return ((current / target) * 100).quantize(Decimal("0.01"))


def calculate_average_rate(
    contributions: list[GoalContribution], today: date
) -> Decimal | None:
    if not contributions:
        return None

    total = calculate_current_amount(contributions)
    if total <= 0:
        return None

    first_date = min(c.date for c in contributions).date()
    days = max((today - first_date).days + 1, 1)
    return (total / days).quantize(Decimal("0.01"))


def predict_completion_date(
    current: Decimal, target: Decimal, average_rate: Decimal | None, today: date
) -> date | None:
    if average_rate is None or average_rate <= 0:
        return None
    if current >= target:
        return None

    remaining = target - current
    days = ceil(remaining / average_rate)
    return today + timedelta(days=days)


def determine_status(current: Decimal, target: Decimal) -> GoalStatus:
    return GoalStatus.ACHIEVED if current >= target else GoalStatus.ACTIVE
