from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from spendlog.core.settings import get_settings
from spendlog.core.uow import UnitOfWork
from spendlog.domain import budget as budget_domain
from spendlog.domain.exceptions import NotFoundError
from spendlog.models import BudgetLimit, User
from spendlog.models.budget_limit import LimitPeriodType
from spendlog.repositories.budget_limit import BudgetLimitRepository
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.budget import (
    BudgetLimitItem,
    BudgetLimitUpsert,
    BudgetsOverview,
    CustomBudgetLimitCreate,
)


class BudgetService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.limits = BudgetLimitRepository(uow.session)
        self.transactions = TransactionRepository(uow.session)
        self.categories = CategoryRepository(uow.session)

    def _resolve_month(self, month: str | None) -> tuple[str, date, datetime, datetime]:
        settings = get_settings()
        resolved = month or datetime.now(settings.default_timezone).strftime("%Y-%m")
        start, end = budget_domain.month_bounds(resolved, tz=settings.default_timezone)
        month_date = date.fromisoformat(f"{resolved}-01")
        return resolved, month_date, start, end

    async def _spent(
        self,
        user_id: int,
        category_id: int | None,
        start: datetime,
        end: datetime,
    ) -> Decimal:
        if category_id is None:
            return await self.transactions.sum_expenses(user_id, start, end)
        spent_map = await self.transactions.expense_by_category(user_id, start, end)
        return spent_map.get(category_id, Decimal("0.00"))

    async def _build_item(
        self,
        user: User,
        limit: BudgetLimit,
        category_name: str | None,
        spent: Decimal,
        period_start: datetime,
        period_end: datetime,
        tz: ZoneInfo,
    ) -> BudgetLimitItem:
        carryover = Decimal("0.00")
        if limit.rollover and limit.period_type in (
            LimitPeriodType.MONTH,
            LimitPeriodType.WEEK,
        ):
            prev_bounds = budget_domain.previous_period_bounds(
                limit.period_type.value,
                period_start,
                period_start_day=user.period_start_day,
                tz=tz,
            )
            if prev_bounds is not None:
                prev_start, prev_end = prev_bounds
                prev_limit_amount: Decimal | None = None
                if limit.period_type == LimitPeriodType.WEEK:
                    prev_limit_amount = limit.amount
                else:
                    prev_month = prev_start.astimezone(tz).date().replace(day=1)
                    prev_limit = await self.limits.get_month_limit_one(
                        user.id, limit.category_id, prev_month
                    )
                    if prev_limit is not None:
                        prev_limit_amount = prev_limit.amount

                if prev_limit_amount is not None:
                    prev_spent = await self._spent(
                        user.id, limit.category_id, prev_start, prev_end
                    )
                    carryover = budget_domain.calculate_rollover(
                        prev_limit_amount, prev_spent, True
                    )

        remaining, percent_used = budget_domain.calc_usage(
            limit.amount, spent, carryover=carryover
        )
        daily_budget, remaining_days = budget_domain.calc_daily_allowance(
            remaining, period_start, period_end
        )
        assert remaining is not None and percent_used is not None
        return BudgetLimitItem(
            id=limit.id,
            category_id=limit.category_id,
            category_name=category_name,
            period_type=limit.period_type,
            start_date=limit.start_date,
            end_date=limit.end_date,
            rollover=limit.rollover,
            period_start=period_start,
            period_end=period_end,
            month=limit.month,
            limit=limit.amount,
            carryover=carryover,
            effective_limit=limit.amount + carryover,
            spent=spent,
            percent_used=percent_used,
            remaining=remaining,
            daily_budget=daily_budget,
            remaining_days=remaining_days,
        )

    async def get_overview(self, user: User, month: str | None) -> BudgetsOverview:
        tz = get_settings().default_timezone
        resolved, month_date, start, end = self._resolve_month(month)

        limits = await self.limits.get_month_limits(user.id, month_date)
        spent_map = await self.transactions.expense_by_category(user.id, start, end)

        overall: BudgetLimitItem | None = None
        categories: list[BudgetLimitItem] = []
        for limit, category_name in limits:
            if limit.category_id is None:
                total_spent = await self.transactions.sum_expenses(user.id, start, end)
                overall = await self._build_item(
                    user, limit, None, total_spent, start, end, tz
                )
            else:
                spent = spent_map.get(limit.category_id, Decimal("0.00"))
                categories.append(
                    await self._build_item(
                        user, limit, category_name, spent, start, end, tz
                    )
                )

        flex_rows = await self.limits.get_flexible_limits(user.id)
        flexible: list[BudgetLimitItem] = []
        for flex_limit, category_name in flex_rows:
            if flex_limit.period_type == LimitPeriodType.WEEK:
                f_start, f_end = budget_domain.week_bounds(tz=tz)
            else:
                assert (
                    flex_limit.start_date is not None
                    and flex_limit.end_date is not None
                )
                f_start, f_end = budget_domain.custom_bounds(
                    flex_limit.start_date, flex_limit.end_date, tz=tz
                )
            f_spent = await self._spent(user.id, flex_limit.category_id, f_start, f_end)
            flexible.append(
                await self._build_item(
                    user, flex_limit, category_name, f_spent, f_start, f_end, tz
                )
            )

        return BudgetsOverview(
            month=resolved, overall=overall, categories=categories, flexible=flexible
        )

    async def upsert_overall(
        self, user: User, data: BudgetLimitUpsert, month: str | None
    ) -> BudgetLimitItem:
        tz = get_settings().default_timezone
        _, month_date, start, end = self._resolve_month(month)
        limit = await self.limits.upsert(
            user.id,
            None,
            data.amount,
            period_type=data.period_type,
            month=month_date,
            rollover=data.rollover,
        )
        if data.period_type == LimitPeriodType.WEEK:
            start, end = budget_domain.week_bounds(tz=tz)
        await self.uow.flush()
        total_spent = await self.transactions.sum_expenses(user.id, start, end)
        return await self._build_item(user, limit, None, total_spent, start, end, tz)

    async def upsert_category(
        self,
        user: User,
        category_id: int,
        data: BudgetLimitUpsert,
        month: str | None,
    ) -> BudgetLimitItem:
        tz = get_settings().default_timezone
        _, month_date, start, end = self._resolve_month(month)

        category = await self.categories.get(user.id, category_id)
        if category is None:
            raise NotFoundError("Category not found")

        limit = await self.limits.upsert(
            user.id,
            category_id,
            data.amount,
            period_type=data.period_type,
            month=month_date,
            rollover=data.rollover,
        )
        if data.period_type == LimitPeriodType.WEEK:
            start, end = budget_domain.week_bounds(tz=tz)
        await self.uow.flush()
        spent_map = await self.transactions.expense_by_category(user.id, start, end)
        return await self._build_item(
            user,
            limit,
            category.name,
            spent_map.get(category_id, Decimal("0.00")),
            start,
            end,
            tz,
        )

    async def delete_overall(
        self, user: User, month: str | None, period_type: LimitPeriodType
    ) -> None:
        _, month_date, _, _ = self._resolve_month(month)
        deleted = await self.limits.delete(user.id, None, month_date, period_type)
        if not deleted:
            raise NotFoundError("Budget limit not found")
        await self.uow.flush()

    async def delete_category(
        self,
        user: User,
        category_id: int,
        month: str | None,
        period_type: LimitPeriodType,
    ) -> None:
        _, month_date, _, _ = self._resolve_month(month)
        deleted = await self.limits.delete(
            user.id, category_id, month_date, period_type
        )
        if not deleted:
            raise NotFoundError("Budget limit not found")
        await self.uow.flush()

    async def create_custom(
        self, user: User, data: CustomBudgetLimitCreate
    ) -> BudgetLimitItem:
        tz = get_settings().default_timezone
        category_name: str | None = None
        if data.category_id is not None:
            category = await self.categories.get(user.id, data.category_id)
            if category is None:
                raise NotFoundError("Category not found")
            category_name = category.name

        limit = await self.limits.create_custom(
            user.id,
            data.category_id,
            data.amount,
            data.start_date,
            data.end_date,
        )
        await self.uow.flush()
        await self.uow.session.refresh(limit)

        c_start, c_end = budget_domain.custom_bounds(
            data.start_date, data.end_date, tz=tz
        )
        spent = await self._spent(user.id, data.category_id, c_start, c_end)
        return await self._build_item(
            user, limit, category_name, spent, c_start, c_end, tz
        )

    async def delete_by_id(self, user: User, limit_id: int) -> None:
        deleted = await self.limits.delete_by_id(user.id, limit_id)
        if not deleted:
            raise NotFoundError("Budget limit not found")
        await self.uow.flush()
