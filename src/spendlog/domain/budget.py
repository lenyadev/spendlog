import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta, timezone
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal
from typing import Literal
from zoneinfo import ZoneInfo

from sqlalchemy import Row

from spendlog.domain.enums import CategoryGroup
from spendlog.domain.exceptions import BusinessRuleError
from spendlog.schemas.report import AllocationGroupItem, AllocationReportResponse
from spendlog.schemas.transaction import TransactionType

type GroupShares = Mapping[CategoryGroup, Decimal]


DEFAULT_TARGET_SHARES: GroupShares = {
    CategoryGroup.NEEDS: Decimal("50.0"),
    CategoryGroup.WANTS: Decimal("30.0"),
    CategoryGroup.FUTURE: Decimal("20.0"),
}
GROUP_LABELS: dict[CategoryGroup, str] = {
    CategoryGroup.NEEDS: "Нужды",
    CategoryGroup.WANTS: "Желания",
    CategoryGroup.FUTURE: "Накопления",
}

CATEGORY_SPIKE_THRESHOLD = Decimal("30")
ANOMALY_SHARE_THRESHOLD = Decimal("40")
LIMIT_WARNING_THRESHOLD = Decimal("80")


@dataclass(frozen=True)
class CategoryDelta:
    category_id: int
    name: str
    group: CategoryGroup
    current_amount: Decimal
    previous_amount: Decimal
    delta_amount: Decimal
    delta_percent: Decimal | None


@dataclass(frozen=True)
class ExpenseItem:
    id: int
    amount: Decimal
    category_name: str
    description: str
    date: datetime


@dataclass(frozen=True)
class LimitStatus:
    category_name: str | None
    spent: Decimal
    limit_amount: Decimal


@dataclass(frozen=True)
class Insight:
    code: Literal[
        "group_share_exceeded", "category_spike", "anomaly_expense", "limit_near"
    ]
    severity: Literal["warning", "info"]
    title: str
    message: str


def month_bounds(
    month: str | date | None = None, tz: ZoneInfo | timezone = UTC
) -> tuple[datetime, datetime]:
    """Границы календарного месяца [start, end) — для навигации по месяцам."""
    if isinstance(month, date):
        year = month.year
        month_num = month.month

    elif isinstance(month, str):
        year, month_num = map(int, month.split("-"))

    else:
        now = datetime.now(tz)
        year = now.year
        month_num = now.month

    first = date(year, month_num, 1)
    if month_num == 12:
        next_first = date(year + 1, 1, 1)
    else:
        next_first = date(year, month_num + 1, 1)

    start = datetime.combine(first, time.min, tzinfo=tz).astimezone(UTC)
    end = datetime.combine(next_first, time.min, tzinfo=tz).astimezone(UTC)
    return start, end


def calc_usage(
    limit: Decimal | None, spent: Decimal, carryover: Decimal = Decimal("0.00")
) -> tuple[Decimal | None, Decimal | None]:
    if limit is None:
        return None, None

    effective_limit = limit + carryover
    remaining = effective_limit - spent
    percent_used = ((spent / effective_limit) * 100).quantize(Decimal("0.01"))
    return remaining, percent_used


def calc_share(amount: Decimal, income: Decimal) -> Decimal | None:
    if income <= 0:
        return None

    share = ((amount / income) * Decimal("100")).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return share


def calc_daily_allowance(
    remaining: Decimal,
    period_start: datetime,
    period_end: datetime,
    now: datetime | None = None,
    tz: ZoneInfo | timezone = UTC,
) -> tuple[Decimal | None, int | None]:
    local_now = (now or datetime.now(tz)).astimezone(tz)
    today_start = datetime.combine(local_now.date(), time.min, tzinfo=tz).astimezone(
        UTC
    )

    if today_start >= period_end:
        return None, None

    effective_start = max(today_start, period_start)
    remaining_days = max(
        1, math.ceil((period_end - effective_start).total_seconds() / 86400)
    )

    if remaining <= 0:
        return Decimal("0"), remaining_days

    daily = (remaining / Decimal(remaining_days)).to_integral_value(
        rounding=ROUND_FLOOR
    )
    return daily, remaining_days


def build_allocation_report(
    month: str,
    rows: list[Row],
    targets: Mapping[CategoryGroup, Decimal | int] | None = None,
    period_start: datetime | None = None,
    period_end: datetime | None = None,
    tz: ZoneInfo | timezone = UTC,
) -> AllocationReportResponse:
    effective_targets = targets or DEFAULT_TARGET_SHARES
    income = Decimal("0.00")
    unallocated = Decimal("0.00")
    by_group: GroupShares = {}
    groups: list[AllocationGroupItem] = []
    for row in rows:
        if row.type == TransactionType.INCOME:
            income += row.total
        else:
            if row.group is None:
                unallocated += row.total
            else:
                by_group[row.group] = by_group.get(row.group, Decimal("0")) + row.total

    total_expense = sum(by_group.values(), Decimal("0.00")) + unallocated
    balance = income - total_expense

    daily_allowance: Decimal | None = None
    remaining_days: int | None = None
    if period_start is not None and period_end is not None:
        daily_allowance, remaining_days = calc_daily_allowance(
            balance, period_start, period_end, tz=tz
        )

    for group, default_target in DEFAULT_TARGET_SHARES.items():
        target_share = effective_targets.get(group, default_target)
        amount = by_group.get(group, Decimal("0.00"))
        item = AllocationGroupItem(
            group=group,
            amount=amount,
            share=calc_share(amount, income),
            target_share=Decimal(target_share).quantize(Decimal("0.1")),
        )
        groups.append(item)
    return AllocationReportResponse(
        month=month,
        income=income,
        groups=groups,
        unallocated_amount=unallocated,
        unallocated_share=calc_share(unallocated, income),
        daily_allowance=daily_allowance,
        remaining_days=remaining_days,
    )


def period_bounds(
    period_start_day: int,
    now: datetime | None = None,
    tz: ZoneInfo | timezone = UTC,
) -> tuple[datetime, datetime]:
    """Границы расчётного периода [start, end) с началом в period_start_day.

    Период содержит момент `now`: старт — ближайшее прошедшее
    period_start_day-число, конец — следующее.
    """
    if not 1 <= period_start_day <= 28:
        raise BusinessRuleError("period_start_day must be between 1 and 28")

    local_now = (now or datetime.now(tz)).astimezone(tz)
    year, month = local_now.year, local_now.month

    def anchor(year: int, month: int) -> date:
        return date(year, month, period_start_day)

    if local_now.date() < anchor(year, month):
        year, month = (year - 1, 12) if month == 1 else (year, month - 1)

    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)

    start = datetime.combine(anchor(year, month), time.min, tzinfo=tz).astimezone(UTC)
    end = datetime.combine(
        anchor(next_year, next_month), time.min, tzinfo=tz
    ).astimezone(UTC)
    return start, end


def period_month(period_start_day: int) -> date:
    """Месяц старта текущего периода."""
    start, _ = period_bounds(period_start_day)
    return start.date().replace(day=1)


def week_bounds(
    now: datetime | None = None, tz: ZoneInfo | timezone = UTC
) -> tuple[datetime, datetime]:
    local_now = (now or datetime.now(tz)).astimezone(tz)
    monday = local_now.date() - timedelta(days=local_now.weekday())
    start_local = datetime.combine(monday, time.min, tzinfo=tz)
    end_local = start_local + timedelta(days=7)
    return (start_local.astimezone(UTC), end_local.astimezone(UTC))


def custom_bounds(
    start_date: date, end_date: date, tz: ZoneInfo | timezone = UTC
) -> tuple[datetime, datetime]:
    if start_date > end_date:
        raise BusinessRuleError("start_date must be <= end_date")
    start = datetime.combine(start_date, time.min, tzinfo=tz).astimezone(UTC)
    end = datetime.combine(
        end_date + timedelta(days=1), time.min, tzinfo=tz
    ).astimezone(UTC)
    return start, end


def previous_period_bounds(
    period_type: str,
    start: datetime,
    period_start_day: int = 1,
    tz: ZoneInfo | timezone = UTC,
) -> tuple[datetime, datetime] | None:
    if period_type == "week":
        return (start - timedelta(days=7), start)
    elif period_type == "month":
        return period_bounds(period_start_day, now=start - timedelta(days=1), tz=tz)
    else:
        return None


def calculate_rollover(
    previous_limit: Decimal, previous_spent: Decimal, rollover: bool
) -> Decimal:
    if not rollover:
        return Decimal("0.00")
    else:
        return max(previous_limit - previous_spent, Decimal("0.00"))


def calculate_delta(
    current: Decimal, previous: Decimal
) -> tuple[Decimal, Decimal | None]:
    delta_amount = current - previous
    if previous == 0:
        delta_percent = None
    else:
        delta_percent = ((delta_amount / previous) * 100).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )
    return delta_amount, delta_percent


def _check_group_shares(
    income_total: Decimal, current_shares: GroupShares, target_shares: GroupShares
) -> list[Insight]:
    insights: list[Insight] = []
    if income_total > 0:
        for group, actual_share in current_shares.items():
            if group not in target_shares or group == CategoryGroup.FUTURE:
                continue
            target_share = target_shares[group]
            if actual_share > target_share:
                label = GROUP_LABELS.get(group, group.value)
                insights.append(
                    Insight(
                        code="group_share_exceeded",
                        severity="warning",
                        title=f"Траты на {label} выше ориентира",
                        message=f"{label}: {actual_share}% при цели {target_share}%",
                    )
                )
        return insights
    return []


def _check_category_spikes(deltas: list[CategoryDelta]) -> list[Insight]:
    insights: list[Insight] = []
    for delta in deltas:
        if (
            delta.delta_percent is not None
            and delta.current_amount > 0
            and delta.delta_percent >= CATEGORY_SPIKE_THRESHOLD
        ):
            insights.append(
                Insight(
                    code="category_spike",
                    severity="warning",
                    title=f"Рост трат: {delta.name}",
                    message=f"Рост на {delta.delta_percent}% к прошлому периоду",
                )
            )
    return insights


def _check_anomalies(expense_items: list[ExpenseItem]) -> list[Insight]:
    insights: list[Insight] = []
    total_sum = sum((item.amount for item in expense_items), Decimal("0"))
    if total_sum <= 0:
        return insights
    for item in expense_items:
        share = calc_share(item.amount, total_sum)
        if share is not None and share >= ANOMALY_SHARE_THRESHOLD:
            desc = item.description or "Операция"
            insights.append(
                Insight(
                    code="anomaly_expense",
                    severity="warning",
                    title=f"Крупная трата: {item.category_name}",
                    message=f"«{desc}» — {share}% всех расходов периода",
                )
            )
    return insights


def _check_limits(limit_statuses: list[LimitStatus]) -> list[Insight]:
    insights: list[Insight] = []
    for limit in limit_statuses:
        if limit.limit_amount <= 0:
            continue
        _, percent_used = calc_usage(limit.limit_amount, limit.spent)
        if percent_used is not None and percent_used >= LIMIT_WARNING_THRESHOLD:
            limit_insight_title = (
                "Общий лимит почти исчерпан"
                if limit.category_name is None
                else f"Лимит {limit.category_name} на исходе"
            )
            insights.append(
                Insight(
                    code="limit_near",
                    severity="warning",
                    title=limit_insight_title,
                    message=f"Использовано {percent_used}% от бюджета",
                )
            )
    return insights


def build_insights(
    income_total: Decimal,
    current_shares: GroupShares,
    target_shares: GroupShares,
    deltas: list[CategoryDelta],
    expense_items: list[ExpenseItem],
    limit_statuses: list[LimitStatus],
) -> list[Insight]:
    return (
        _check_group_shares(income_total, current_shares, target_shares)
        + _check_anomalies(expense_items)
        + _check_category_spikes(deltas)
        + _check_limits(limit_statuses)
    )
