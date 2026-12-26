from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import Row, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import BudgetLimit, Category, Transaction
from spendlog.models.transaction import TransactionType
from spendlog.schemas.report import ReportFilters


class AnalyticsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def expense_totals_by_category(
        self, user_id: int, start: datetime, end: datetime
    ) -> list[Row]:
        stmt = (
            select(
                Category.id,
                Category.name,
                Category.group,
                func.sum(Transaction.amount).label("total"),
            )
            .join_from(Transaction, Category)
            .where(
                Transaction.user_id == user_id,
                Transaction.type == TransactionType.EXPENSE,
                Transaction.date >= start,
                Transaction.date < end,
            )
            .group_by(Category.id, Category.name, Category.group)
        )
        return list((await self.session.execute(stmt)).all())

    async def period_income_total(
        self, user_id: int, start: datetime, end: datetime
    ) -> Decimal:
        stmt = select(
            func.coalesce(func.sum(Transaction.amount), Decimal("0.00"))
        ).where(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.INCOME,
            Transaction.date >= start,
            Transaction.date < end,
        )
        return (await self.session.scalar(stmt)) or Decimal("0.00")

    async def period_expenses(
        self,
        user_id: int,
        start: datetime,
        end: datetime,
        limit: int | None = None,
    ) -> list[Row]:
        stmt = (
            select(
                Transaction.id,
                Transaction.amount,
                Transaction.comment.label("description"),
                Transaction.date,
                func.coalesce(Category.name, "Без категории").label("category_name"),
            )
            .outerjoin_from(Transaction, Category)
            .where(
                Transaction.user_id == user_id,
                Transaction.type == TransactionType.EXPENSE,
                Transaction.date >= start,
                Transaction.date < end,
            )
            .order_by(Transaction.amount.desc(), Transaction.date.desc())
        )
        if limit is not None:
            stmt = stmt.limit(limit)
        return list((await self.session.execute(stmt)).all())

    async def period_limits(self, user_id: int, month: date) -> list[Row]:
        stmt = (
            select(
                BudgetLimit.category_id,
                BudgetLimit.amount,
                Category.name.label("category_name"),
            )
            .outerjoin_from(BudgetLimit, Category)
            .where(BudgetLimit.user_id == user_id, BudgetLimit.month == month)
        )
        return list((await self.session.execute(stmt)).all())

    async def totals_by_category(
        self, user_id: int, filters: ReportFilters
    ) -> list[Row]:
        total_col = func.sum(Transaction.amount).label("total")
        conditions = [Transaction.user_id == user_id]
        if filters.type is not None:
            conditions.append(Transaction.type == filters.type)
        if filters.date_from is not None:
            conditions.append(Transaction.date >= filters.date_from)
        if filters.date_to is not None:
            conditions.append(Transaction.date < filters.date_to + timedelta(days=1))

        stmt = (
            select(Category.id, Category.name, Category.group, total_col)
            .select_from(Transaction)
            .join(Category, Category.id == Transaction.category_id)
            .where(*conditions)
            .group_by(Category.id, Category.name, Category.group)
            .order_by(total_col.desc(), Category.name)
        )
        return list((await self.session.execute(stmt)).all())

    async def totals_by_group(
        self, user_id: int, start: datetime, end: datetime
    ) -> list[Row]:
        total_col = func.sum(Transaction.amount).label("total")
        stmt = (
            select(Transaction.type, Category.group, total_col)
            .outerjoin_from(Transaction, Category)
            .where(
                Transaction.user_id == user_id,
                Transaction.date >= start,
                Transaction.date < end,
            )
            .group_by(Transaction.type, Category.group)
        )
        return list((await self.session.execute(stmt)).all())
