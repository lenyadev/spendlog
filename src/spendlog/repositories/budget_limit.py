from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.domain.exceptions import BusinessRuleError
from spendlog.models import BudgetLimit, Category
from spendlog.models.budget_limit import LimitPeriodType


class BudgetLimitRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_month_limits(
        self, user_id: int, month: date
    ) -> list[tuple[BudgetLimit, str | None]]:
        stmt = (
            select(BudgetLimit, Category.name)
            .outerjoin(Category, BudgetLimit.category_id == Category.id)
            .where(
                BudgetLimit.user_id == user_id,
                BudgetLimit.month == month,
                BudgetLimit.period_type == LimitPeriodType.MONTH,
            )
            .order_by(Category.name.asc().nulls_first())
        )
        result = await self.session.execute(stmt)
        return list(result.tuples().all())

    async def get_month_limit_one(
        self, user_id: int, category_id: int | None, month: date
    ) -> BudgetLimit | None:
        category_cond = (
            BudgetLimit.category_id.is_(None)
            if category_id is None
            else BudgetLimit.category_id == category_id
        )
        stmt = select(BudgetLimit).where(
            BudgetLimit.user_id == user_id,
            BudgetLimit.period_type == LimitPeriodType.MONTH,
            BudgetLimit.month == month,
            category_cond,
        )
        return await self.session.scalar(stmt)

    async def upsert(
        self,
        user_id: int,
        category_id: int | None,
        amount: Decimal,
        *,
        period_type: LimitPeriodType = LimitPeriodType.MONTH,
        month: date | None = None,
        rollover: bool = False,
    ) -> BudgetLimit:
        effective_month = month if period_type == LimitPeriodType.MONTH else None
        index_elements = (
            ["user_id", "category_id", "month"]
            if period_type == LimitPeriodType.MONTH
            else ["user_id", "category_id"]
        )
        index_where = (
            text("period_type = 'month'")
            if period_type == LimitPeriodType.MONTH
            else text("period_type = 'week'")
        )

        stmt = (
            pg_insert(BudgetLimit)
            .values(
                user_id=user_id,
                category_id=category_id,
                period_type=period_type,
                month=effective_month,
                amount=amount,
                rollover=rollover,
            )
            .on_conflict_do_update(
                index_elements=index_elements,
                set_={"amount": amount, "rollover": rollover},
                index_where=index_where,
            )
            .returning(BudgetLimit)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def delete(
        self,
        user_id: int,
        category_id: int | None,
        month: date | None = None,
        period_type: LimitPeriodType = LimitPeriodType.MONTH,
    ) -> bool:
        category_cond = (
            BudgetLimit.category_id.is_(None)
            if category_id is None
            else BudgetLimit.category_id == category_id
        )
        conditions = [
            category_cond,
            BudgetLimit.user_id == user_id,
            BudgetLimit.period_type == period_type,
        ]
        if period_type == LimitPeriodType.MONTH:
            conditions.append(BudgetLimit.month == month)
        if period_type == LimitPeriodType.CUSTOM:
            raise BusinessRuleError("Use delete_by_id for custom limits")

        stmt = delete(BudgetLimit).where(*conditions).returning(BudgetLimit.id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def delete_by_id(self, user_id: int, limit_id: int) -> bool:
        stmt = (
            delete(BudgetLimit)
            .where(BudgetLimit.id == limit_id, BudgetLimit.user_id == user_id)
            .returning(BudgetLimit.id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def get_flexible_limits(
        self, user_id: int
    ) -> list[tuple[BudgetLimit, str | None]]:
        stmt = (
            select(BudgetLimit, Category.name)
            .outerjoin(Category, BudgetLimit.category_id == Category.id)
            .where(
                BudgetLimit.user_id == user_id,
                BudgetLimit.period_type.in_(
                    [LimitPeriodType.WEEK, LimitPeriodType.CUSTOM]
                ),
            )
            .order_by(
                BudgetLimit.period_type.asc(),
                Category.name.asc().nulls_first(),
                BudgetLimit.start_date.asc().nulls_first(),
            )
        )
        result = await self.session.execute(stmt)
        return list(result.tuples().all())

    async def create_custom(
        self,
        user_id: int,
        category_id: int | None,
        amount: Decimal,
        start_date: date,
        end_date: date,
    ) -> BudgetLimit:
        limit = BudgetLimit(
            user_id=user_id,
            category_id=category_id,
            period_type=LimitPeriodType.CUSTOM,
            amount=amount,
            start_date=start_date,
            end_date=end_date,
            rollover=False,
        )
        self.session.add(limit)
        return limit
