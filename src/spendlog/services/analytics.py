from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import Row

from spendlog.core.settings import get_settings
from spendlog.core.uow import UnitOfWork
from spendlog.domain import budget
from spendlog.models import User
from spendlog.repositories.analytics import AnalyticsRepository
from spendlog.schemas.analytics import (
    AnalyticsComparisonResponse,
    CategoryComparisonItem,
    GroupComparisonItem,
    InsightItem,
    TopExpenseItem,
)
from spendlog.schemas.report import (
    AllocationReportResponse,
    CategoryReport,
    CategoryTotal,
    ReportFilters,
)


class AnalyticsService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.analytics = AnalyticsRepository(uow.session)

    def _build_category_comparisons(
        self,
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
                category_deltas.append(
                    budget.CategoryDelta(
                        category_id=category_id,
                        name=row.name,
                        group=row.group,
                        current_amount=current_amount,
                        previous_amount=previous_amount,
                        delta_amount=delta_amount,
                        delta_percent=delta_percent,
                    )
                )
        categories.sort(key=lambda x: x.current_amount, reverse=True)
        return categories, category_deltas

    def _build_group_comparisons(
        self,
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

    async def get_comparison(self, user: User) -> AnalyticsComparisonResponse:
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

        current_categories = await self.analytics.expense_totals_by_category(
            user.id, start, end
        )
        previous_categories = await self.analytics.expense_totals_by_category(
            user.id, prev_start, prev_end
        )
        income_total = await self.analytics.period_income_total(user.id, start, end)
        expense_rows = await self.analytics.period_expenses(user.id, start, end)
        limit_rows = await self.analytics.period_limits(user.id, limit_month)

        categories, category_deltas = self._build_category_comparisons(
            current_categories, previous_categories
        )
        groups, current_shares = self._build_group_comparisons(categories, income_total)

        total_current = sum((row.amount for row in expense_rows), Decimal("0.00"))
        total_previous = sum(
            (row.total for row in previous_categories), Decimal("0.00")
        )
        total_delta_amount, total_delta_percent = budget.calculate_delta(
            total_current, total_previous
        )

        expense_items = [
            budget.ExpenseItem(
                id=row.id,
                amount=row.amount,
                category_name=row.category_name,
                description=row.description or "",
                date=row.date,
            )
            for row in expense_rows
        ]

        spent_by_categories = {row.id: row.total for row in current_categories}
        limit_items = [
            budget.LimitStatus(
                category_name=row.category_name,
                spent=total_current
                if row.category_id is None
                else spent_by_categories.get(row.category_id, Decimal("0.00")),
                limit_amount=row.amount,
            )
            for row in limit_rows
        ]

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

    async def get_categories_report(
        self, user: User, filters: ReportFilters
    ) -> CategoryReport:
        rows = await self.analytics.totals_by_category(user.id, filters)
        items = [
            CategoryTotal(
                category_id=row.id,
                category_name=row.name,
                group=row.group,
                total=row.total,
            )
            for row in rows
        ]
        total = sum((item.total for item in items), Decimal("0.00"))
        return CategoryReport(items=items, total=total)

    async def get_allocation_report(
        self, user: User, month: str | None
    ) -> AllocationReportResponse:
        settings = get_settings()
        resolved_month = month or datetime.now(settings.default_timezone).strftime(
            "%Y-%m"
        )
        start, end = budget.month_bounds(resolved_month, tz=settings.default_timezone)
        rows = await self.analytics.totals_by_group(user.id, start, end)
        targets = {
            budget.CategoryGroup.NEEDS: user.needs_percent,
            budget.CategoryGroup.WANTS: user.wants_percent,
            budget.CategoryGroup.FUTURE: user.future_percent,
        }
        return budget.build_allocation_report(
            resolved_month,
            rows,
            targets,
            period_start=start,
            period_end=end,
            tz=settings.default_timezone,
        )
