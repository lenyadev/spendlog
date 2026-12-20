from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Row, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import BudgetLimit, Category, Transaction
from spendlog.models.transaction import TransactionType


async def expense_totals_by_category(
    session: AsyncSession, user_id: int, start: datetime, end: datetime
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
    result = await session.execute(stmt)
    return list(result.all())


async def period_income_total(
    session: AsyncSession, user_id: int, start: datetime, end: datetime
) -> Decimal:
    stmt = select(func.coalesce(func.sum(Transaction.amount), Decimal("0.00"))).where(
        Transaction.user_id == user_id,
        Transaction.type == TransactionType.INCOME,
        Transaction.date >= start,
        Transaction.date < end,
    )
    return (await session.scalar(stmt)) or Decimal("0.00")


async def period_expenses(
    session: AsyncSession,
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
    result = await session.execute(stmt)
    return list(result.all())


async def period_limits(session: AsyncSession, user_id: int, month: date) -> list[Row]:
    stmt = (
        select(
            BudgetLimit.category_id,
            BudgetLimit.amount,
            Category.name.label("category_name"),
        )
        .outerjoin_from(BudgetLimit, Category)
        .where(BudgetLimit.user_id == user_id, BudgetLimit.month == month)
    )
    result = await session.execute(stmt)
    return list(result.all())
