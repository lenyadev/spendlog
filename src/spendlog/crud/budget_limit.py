from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import BudgetLimit, Category


async def get_month_limits(
    session: AsyncSession, user_id: int, month: date
) -> list[tuple[BudgetLimit, str | None]]:
    stmt = (
        select(BudgetLimit, Category.name)
        .outerjoin(Category, BudgetLimit.category_id == Category.id)
        .where(BudgetLimit.user_id == user_id, BudgetLimit.month == month)
        .order_by(Category.name.asc().nulls_first())
    )
    result = await session.execute(stmt)
    return list(result.tuples().all())


async def upsert_limit(
    session: AsyncSession,
    user_id: int,
    category_id: int | None,
    month: date,
    amount: Decimal,
) -> BudgetLimit:
    stmt = (
        pg_insert(BudgetLimit)
        .values(user_id=user_id, category_id=category_id, month=month, amount=amount)
        .on_conflict_do_update(
            index_elements=["user_id", "category_id", "month"],
            set_={"amount": amount},
            index_where=text("period_type = 'month'"),
        )
        .returning(BudgetLimit)
    )
    result = await session.execute(stmt)
    await session.commit()
    return result.scalar_one()


async def delete_limit(
    session: AsyncSession, user_id: int, category_id: int | None, month: date
) -> bool:
    category_cond = (
        BudgetLimit.category_id.is_(None)
        if category_id is None
        else BudgetLimit.category_id == category_id
    )
    stmt = (
        delete(BudgetLimit)
        .where(
            BudgetLimit.user_id == user_id, BudgetLimit.month == month, category_cond
        )
        .returning(BudgetLimit.id)
    )
    result = await session.execute(stmt)
    await session.commit()
    return result.scalar_one_or_none() is not None
