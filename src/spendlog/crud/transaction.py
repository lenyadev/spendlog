from datetime import datetime
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.repositories.transaction import TransactionRepository


async def sum_expenses(
    session: AsyncSession, user_id: int, start: datetime, end: datetime
) -> Decimal:
    return await TransactionRepository(session).sum_expenses(user_id, start, end)


async def expense_by_category(
    session: AsyncSession, user_id: int, start: datetime, end: datetime
) -> dict[int, Decimal]:
    return await TransactionRepository(session).expense_by_category(user_id, start, end)
