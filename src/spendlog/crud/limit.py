from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import BudgetLimit


async def get_by_month(
    session: AsyncSession, user_id: int, month: date
) -> BudgetLimit | None:
    stmt = select(BudgetLimit).where(
        BudgetLimit.user_id == user_id,
        BudgetLimit.month == month,
        BudgetLimit.category_id.is_(None),
    )
    return await session.scalar(stmt)


async def create(
    session: AsyncSession, user_id: int, month: date, amount: Decimal
) -> BudgetLimit:
    limit = BudgetLimit(user_id=user_id, month=month, amount=amount)
    session.add(limit)
    await session.commit()
    await session.refresh(limit)
    return limit


async def update(
    session: AsyncSession, monthly_limit: BudgetLimit, amount: Decimal
) -> BudgetLimit:
    monthly_limit.amount = amount
    await session.commit()
    await session.refresh(monthly_limit)
    return monthly_limit


async def delete(session: AsyncSession, limit: BudgetLimit) -> None:
    await session.delete(limit)
    await session.commit()
