from datetime import timedelta
from decimal import Decimal

from fastapi import APIRouter
from sqlalchemy import Row

from spendlog.core.dependencies import CurrentUserDep, SessionDep
from spendlog.core.settings import get_settings
from spendlog.crud import analytics as analytics_crud
from spendlog.domain import budget
from spendlog.schemas.analytics import (
    AnalyticsComparisonResponse,
    CategoryComparisonItem,
    GroupComparisonItem,
    InsightItem,
    TopExpenseItem,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _build_category_comparisons(
    current_categories: list[Row],
    previous_categories: list[Row],
) -> tuple[list[CategoryComparisonItem], list[budget.CategoryDelta]]:
    current_by_id = {row.id: row for row in current_categories}
    previous_by_id = {row.id: row for row in previous_categories}

    categories: list[CategoryComparisonItem] = []
    category_deltas: list[budget.CategoryDelta] = []
    for category_id in current_by_id.keys() | previous_by_id.keys():
        row = current_by_id.get(category_id) or previous_by_id[category_id]
        current_amount = (
            current_by_id[category_id].total
            if category_id in current_by_id
            else Decimal("0.00")
        )
        previous_amount = (
            previous_by_id[category_id].total
            if category_id in previous_by_id
            else Decimal("0.00")
        )
        delta_amount, delta_percent = budget.calculate_delta(
            current_amount, previous_amount
        )
        item = CategoryComparisonItem(
            category_id=category_id,
            name=row.name,
            group=row.group,
            current_amount=current_amount,
            previous_amount=previous_amount,
            delta_amount=delta_amount,
            delta_percent=delta_percent,
        )
        categories.append(item)
        if row.group is not None:
            delta = budget.CategoryDelta(
                category_id=category_id,
                name=row.name,
                group=row.group,
                current_amount=current_amount,
                previous_amount=previous_amount,
                delta_amount=delta_amount,
                delta_percent=delta_percent,
            )
            category_deltas.append(delta)
    categories.sort(key=lambda x: x.current_amount, reverse=True)
    return categories, category_deltas


def _build_group_comparisons(
    categories: list[CategoryComparisonItem],
    income_total: Decimal,
) -> tuple[list[GroupComparisonItem], dict[budget.CategoryGroup, Decimal]]:
    current_by_group: dict[budget.CategoryGroup, Decimal] = {}
    previous_by_group: dict[budget.CategoryGroup, Decimal] = {}

    for category in categories:
        if category.group is None:
            continue
        current_by_group[category.group] = (
            current_by_group.get(category.group, Decimal("0.00"))
            + category.current_amount
        )
        previous_by_group[category.group] = (
            previous_by_group.get(category.group, Decimal("0.00"))
            + category.previous_amount
        )

    groups: list[GroupComparisonItem] = []
    current_shares: dict[budget.CategoryGroup, Decimal] = {}
    for group in budget.CategoryGroup:
        current_amount = current_by_group.get(group, Decimal("0.00"))
        previous_amount = previous_by_group.get(group, Decimal("0.00"))
        delta_amount, delta_percent = budget.calculate_delta(
            current_amount, previous_amount
        )
        groups.append(
            GroupComparisonItem(
                group=group,
                current_amount=current_amount,
                previous_amount=previous_amount,
                delta_amount=delta_amount,
                delta_percent=delta_percent,
            )
        )
        share = budget.calc_share(current_amount, income_total)
        if share is not None:
            current_shares[group] = share
    return groups, current_shares


@router.get("/comparison", response_model=AnalyticsComparisonResponse)
async def get_comparison_analytics(session: SessionDep, user: CurrentUserDep):
    settings = get_settings()
    start, end = budget.period_bounds(
        user.period_start_day, tz=settings.default_timezone
    )
    prev_start, prev_end = budget.period_bounds(
        user.period_start_day,
        now=start - timedelta(days=1),
        tz=settings.default_timezone,
    )
    limit_month = start.astimezone(settings.default_timezone).date().replace(day=1)
    current_categories = await analytics_crud.expense_totals_by_category(
        session, user.id, start, end
    )
    previous_categories = await analytics_crud.expense_totals_by_category(
        session, user.id, prev_start, prev_end
    )
    income_total = await analytics_crud.period_income_total(
        session, user.id, start, end
    )
    expense_rows = await analytics_crud.period_expenses(session, user.id, start, end)
    limit_rows = await analytics_crud.period_limits(session, user.id, limit_month)

    categories, category_deltas = _build_category_comparisons(
        current_categories, previous_categories
    )
    groups, current_shares = _build_group_comparisons(categories, income_total)

    total_current = sum((row.amount for row in expense_rows), Decimal("0.00"))
    total_previous = sum((row.total for row in previous_categories), Decimal("0.00"))
    total_delta_amount, total_delta_percent = budget.calculate_delta(
        total_current, total_previous
    )

    expense_items: list[budget.ExpenseItem] = []
    for row in expense_rows:
        expense_items.append(
            budget.ExpenseItem(
                id=row.id,
                amount=row.amount,
                category_name=row.category_name,
                description=row.description or "",
                date=row.date,
            )
        )

    spent_by_categories = {row.id: row.total for row in current_categories}

    limit_items: list[budget.LimitStatus] = []
    for row in limit_rows:
        limit_items.append(
            budget.LimitStatus(
                category_name=row.category_name,
                spent=total_current
                if row.category_id is None
                else spent_by_categories.get(row.category_id, Decimal("0.00")),
                limit_amount=row.amount,
            )
        )

    target_shares = {
        budget.CategoryGroup.NEEDS: Decimal(user.needs_percent),
        budget.CategoryGroup.WANTS: Decimal(user.wants_percent),
        budget.CategoryGroup.FUTURE: Decimal(user.future_percent),
    }
    raw_insights = budget.build_insights(
        income_total,
        current_shares,
        target_shares,
        category_deltas,
        expense_items,
        limit_items,
    )
    insights = [InsightItem.model_validate(item) for item in raw_insights]

    top_expenses = [TopExpenseItem.model_validate(row) for row in expense_rows[:5]]
    return AnalyticsComparisonResponse(
        period_start=start,
        period_end=end,
        previous_period_start=prev_start,
        previous_period_end=prev_end,
        current_amount=total_current,
        previous_amount=total_previous,
        delta_amount=total_delta_amount,
        delta_percent=total_delta_percent,
        groups=groups,
        categories=categories,
        top_expenses=top_expenses,
        insights=insights,
    )
