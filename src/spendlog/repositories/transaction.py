from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import ColumnElement, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from spendlog.domain.transactions import TransactionFilter
from spendlog.models import Category, Transaction, TransactionTag
from spendlog.models.transaction import TransactionType


class TransactionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def _conditions(
        self, user_id: int, filters: TransactionFilter
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = [Transaction.user_id == user_id]
        if filters.type is not None:
            conditions.append(Transaction.type == filters.type)
        if filters.category_id is not None:
            conditions.append(Transaction.category_id == filters.category_id)
        if filters.date_from is not None:
            conditions.append(Transaction.date >= filters.date_from)
        if filters.date_to is not None:
            conditions.append(Transaction.date <= filters.date_to)
        if filters.group is not None:
            conditions.append(
                Transaction.category_id.in_(
                    select(Category.id).where(Category.group == filters.group)
                )
            )
        if filters.tag_ids:
            conditions.append(
                exists().where(
                    TransactionTag.transaction_id == Transaction.id,
                    TransactionTag.tag_id.in_(filters.tag_ids),
                )
            )
        if filters.search:
            conditions.append(Transaction.comment.ilike(f"%{filters.search}%"))
        return conditions

    async def get(self, user_id: int, transaction_id: int) -> Transaction | None:
        stmt = (
            select(Transaction)
            .where(Transaction.user_id == user_id, Transaction.id == transaction_id)
            .options(selectinload(Transaction.tags))
        )
        return await self.session.scalar(stmt)

    async def list_for_user(
        self,
        user_id: int,
        filters: TransactionFilter,
        limit: int,
        offset: int,
    ) -> list[Transaction]:
        stmt = (
            select(Transaction)
            .where(*self._conditions(user_id, filters))
            .options(selectinload(Transaction.tags))
            .order_by(Transaction.date.desc(), Transaction.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list((await self.session.scalars(stmt)).all())

    async def count_for_user(self, user_id: int, filters: TransactionFilter) -> int:
        stmt = (
            select(func.count())
            .select_from(Transaction)
            .where(*self._conditions(user_id, filters))
        )
        return (await self.session.scalar(stmt)) or 0

    async def sum_expenses(
        self, user_id: int, start: datetime, end: datetime
    ) -> Decimal:
        stmt = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.EXPENSE,
            Transaction.date >= start,
            Transaction.date < end,
        )
        return Decimal(await self.session.scalar(stmt) or 0)

    async def expense_by_category(
        self, user_id: int, start: datetime, end: datetime
    ) -> dict[int, Decimal]:
        stmt = (
            select(
                Transaction.category_id,
                func.coalesce(func.sum(Transaction.amount), 0).label("total"),
            )
            .where(
                Transaction.user_id == user_id,
                Transaction.type == TransactionType.EXPENSE,
                Transaction.date >= start,
                Transaction.date < end,
            )
            .group_by(Transaction.category_id)
        )
        result = await self.session.execute(stmt)
        return {row.category_id: Decimal(row.total) for row in result.all()}

    async def exists_for_recurring(
        self, recurring_payment_id: int, due_date: date
    ) -> bool:
        stmt = (
            select(func.count())
            .select_from(Transaction)
            .where(
                Transaction.recurring_payment_id == recurring_payment_id,
                Transaction.recurring_due_date == due_date,
            )
        )
        return (await self.session.scalar(stmt) or 0) > 0

    def add(self, transaction: Transaction) -> None:
        self.session.add(transaction)

    async def delete(self, transaction: Transaction) -> None:
        await self.session.delete(transaction)

    async def get_by_idempotency_key(
        self, user_id: int, idempotency_key: str
    ) -> Transaction | None:
        stmt = (
            select(Transaction)
            .where(
                Transaction.user_id == user_id,
                Transaction.idempotency_key == idempotency_key,
            )
            .options(selectinload(Transaction.tags))
        )
        return await self.session.scalar(stmt)

    async def get_last_bot_transaction(self, user_id: int) -> Transaction | None:
        stmt = (
            select(Transaction)
            .where(
                Transaction.user_id == user_id,
                Transaction.idempotency_key.is_not(None),
                Transaction.idempotency_key.like("tg:%"),
            )
            .options(selectinload(Transaction.tags))
            .order_by(Transaction.created_at.desc(), Transaction.id.desc())
            .limit(1)
        )
        return await self.session.scalar(stmt)

    async def suggest_category_by_comment(
        self, user_id: int, comment: str
    ) -> int | None:
        normalized = comment.strip().lower()
        if not normalized:
            return None
        stmt = (
            select(Transaction.category_id)
            .where(
                Transaction.user_id == user_id,
                Transaction.comment.is_not(None),
                func.lower(Transaction.comment) == normalized,
            )
            .order_by(Transaction.created_at.desc(), Transaction.id.desc())
            .limit(1)
        )
        return await self.session.scalar(stmt)
