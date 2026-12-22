from collections.abc import Mapping
from datetime import UTC, date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import Row

from spendlog.models.category import CategoryGroup
from spendlog.schemas.report import AllocationGroupItem, AllocationReportResponse
from spendlog.schemas.transaction import TransactionType

DEFAULT_TARGET_SHARES: dict[CategoryGroup, Decimal] = {
    CategoryGroup.NEEDS: Decimal("50.0"),
    CategoryGroup.WANTS: Decimal("30.0"),
    CategoryGroup.FUTURE: Decimal("20.0"),
}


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


def build_allocation_report(
    month: str,
    rows: list[Row],
    targets: Mapping[CategoryGroup, Decimal | int] | None = None,
) -> AllocationReportResponse:
    effective_targets = targets or DEFAULT_TARGET_SHARES
    income = Decimal("0.00")
    unallocated = Decimal("0.00")
    by_group: dict[CategoryGroup, Decimal] = {}
    groups: list[AllocationGroupItem] = []
    for row in rows:
        if row.type == TransactionType.INCOME:
            income += row.total
        else:
            if row.group is None:
                unallocated += row.total
            else:
                by_group[row.group] = by_group.get(row.group, Decimal("0")) + row.total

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
        raise ValueError("period_start_day must be between 1 and 28")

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
        raise ValueError("start_date must be <= end_date")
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
