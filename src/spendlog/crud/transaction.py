from datetime import datetime
from decimal import Decimal

from sqlalchemy import ColumnElement, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from spendlog.models import Category, Tag, Transaction, TransactionTag
from spendlog.schemas.transaction import (
    TransactionCreate,
    TransactionFilters,
    TransactionType,
    TransactionUpdate,
)
from spendlog.tags import normalize_tag_ids


async def _load_user_tags(
    session: AsyncSession, user_id: int, tag_ids: list[int]
) -> list[Tag]:
    if not tag_ids:
        return []

    stmt = select(Tag).where(Tag.user_id == user_id, Tag.id.in_(tag_ids))
    tags = list((await session.scalars(stmt)).all())
    if len(tags) != len(tag_ids):
        raise ValueError("tag not found")
    return tags


def build_conditions(
    user_id: int, filters: TransactionFilters
) -> list[ColumnElement[bool]]:
    conditions = [Transaction.user_id == user_id]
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


async def sum_expenses(
    session: AsyncSession, user_id: int, start: datetime, end: datetime
) -> Decimal:
    stmt = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
        Transaction.user_id == user_id,
        Transaction.type == TransactionType.EXPENSE,
        Transaction.date >= start,
        Transaction.date < end,
    )
    result = await session.scalar(stmt)
    return Decimal(result or 0)


async def get(
    session: AsyncSession, user_id: int, transaction_id: int
) -> Transaction | None:
    stmt = (
        select(Transaction)
        .where(Transaction.user_id == user_id, Transaction.id == transaction_id)
        .options(selectinload(Transaction.tags))
    )
    return await session.scalar(stmt)


async def list_for_user(
    session: AsyncSession,
    user_id: int,
    filters: TransactionFilters,
    limit: int,
    offset: int,
) -> list[Transaction]:
    conditions = build_conditions(user_id, filters)
    stmt = (
        select(Transaction)
        .where(*conditions)
        .options(selectinload(Transaction.tags))
        .order_by(Transaction.date.desc(), Transaction.id.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await session.scalars(stmt)
    return list(result.all())


async def count_for_user(
    session: AsyncSession, user_id: int, filters: TransactionFilters
) -> int:
    conditions = build_conditions(user_id, filters)
    stmt = select(func.count()).select_from(Transaction).where(*conditions)
    result = await session.scalar(stmt)
    return result or 0


async def expense_by_category(
    session: AsyncSession, user_id: int, start: datetime, end: datetime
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
    result = await session.execute(stmt)
    return {row.category_id: Decimal(row.total) for row in result.all()}


async def create(
    session: AsyncSession, user_id: int, data: TransactionCreate
) -> Transaction:
    tag_ids = normalize_tag_ids(data.tag_ids)
    tags = await _load_user_tags(session, user_id, tag_ids)
    transaction = Transaction(
        user_id=user_id,
        type=data.type,
        amount=data.amount,
        date=data.date,
        category_id=data.category_id,
        comment=data.comment,
        tags=tags,
    )
    session.add(transaction)
    await session.commit()
    await session.refresh(transaction, attribute_names=["tags"])
    return transaction


async def update(
    session: AsyncSession, transaction: Transaction, data: TransactionUpdate
) -> Transaction:
    update_data = data.model_dump(exclude={"tag_ids"})
    for key, value in update_data.items():
        setattr(transaction, key, value)

    if data.tag_ids is not None:
        tag_ids = normalize_tag_ids(data.tag_ids)
        transaction.tags = await _load_user_tags(session, transaction.user_id, tag_ids)

    await session.commit()
    await session.refresh(transaction, attribute_names=["tags"])
    return transaction


async def delete(session: AsyncSession, transaction: Transaction) -> None:
    await session.delete(transaction)
    await session.commit()
