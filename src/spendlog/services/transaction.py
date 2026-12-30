from datetime import UTC, date, datetime
from decimal import Decimal

from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import BusinessRuleError, NotFoundError
from spendlog.domain.tags import normalize_tag_ids
from spendlog.domain.transactions import TransactionFilter
from spendlog.models import RecurringPayment, Tag, Transaction
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.tag import TagRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.transaction import (
    TransactionCreate,
    TransactionFilters,
    TransactionUpdate,
)


class TransactionService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.transactions = TransactionRepository(uow.session)
        self.categories = CategoryRepository(uow.session)
        self.tags = TagRepository(uow.session)

    async def _ensure_category(self, user_id: int, category_id: int) -> None:
        if await self.categories.get(user_id, category_id) is None:
            raise NotFoundError("Category not found")

    async def _resolve_tags(self, user_id: int, tag_ids: list[int]) -> list[Tag]:
        normalized = normalize_tag_ids(tag_ids)
        tags = await self.tags.get_by_ids(user_id, normalized)
        if len(tags) != len(normalized):
            raise BusinessRuleError("tag not found")
        return tags

    def _to_filter(self, filters: TransactionFilters) -> TransactionFilter:
        return TransactionFilter(**filters.model_dump())

    async def get(self, user_id: int, transaction_id: int) -> Transaction:
        transaction = await self.transactions.get(user_id, transaction_id)
        if transaction is None:
            raise NotFoundError("Transaction not found")
        return transaction

    async def update_amount(
        self, user_id: int, transaction_id: int, amount: Decimal
    ) -> Transaction:
        transaction = await self.get(user_id, transaction_id)
        transaction.amount = amount
        await self.uow.flush()
        await self.uow.session.refresh(transaction, attribute_names=["tags"])
        return transaction

    async def get_page(
        self,
        user_id: int,
        filters: TransactionFilters,
        limit: int,
        offset: int,
    ) -> tuple[list[Transaction], int]:
        domain_filters = self._to_filter(filters)
        items = await self.transactions.list_for_user(
            user_id, domain_filters, limit, offset
        )
        total = await self.transactions.count_for_user(user_id, domain_filters)
        return items, total

    async def create(self, user_id: int, data: TransactionCreate) -> Transaction:
        await self._ensure_category(user_id, data.category_id)
        tags = await self._resolve_tags(user_id, data.tag_ids)

        transaction = Transaction(
            user_id=user_id,
            type=data.type,
            amount=data.amount,
            date=data.date,
            category_id=data.category_id,
            comment=data.comment,
            tags=tags,
        )
        self.transactions.add(transaction)
        await self.uow.flush()
        await self.uow.session.refresh(transaction, attribute_names=["tags"])
        return transaction

    async def update(
        self, user_id: int, transaction_id: int, data: TransactionUpdate
    ) -> Transaction:
        transaction = await self.get(user_id, transaction_id)
        await self._ensure_category(user_id, data.category_id)

        update_data = data.model_dump(exclude={"tag_ids"})
        for key, value in update_data.items():
            setattr(transaction, key, value)

        if data.tag_ids is not None:
            transaction.tags = await self._resolve_tags(user_id, data.tag_ids)

        await self.uow.flush()
        await self.uow.session.refresh(transaction, attribute_names=["tags"])
        return transaction

    async def create_from_recurring(
        self, user_id: int, recurring: RecurringPayment, due_date: date
    ) -> Transaction:
        transaction = Transaction(
            user_id=user_id,
            type=recurring.type,
            amount=recurring.amount,
            date=datetime(due_date.year, due_date.month, due_date.day, tzinfo=UTC),
            category_id=recurring.category_id,
            comment=recurring.comment,
            tags=list(recurring.tags),
            recurring_payment_id=recurring.id,
            recurring_due_date=due_date,
        )
        self.transactions.add(transaction)
        await self.uow.flush()
        return transaction

    async def create_from_bot(
        self, user_id: int, data: TransactionCreate, idempotency_key: str
    ) -> Transaction:
        existing = await self.transactions.get_by_idempotency_key(
            user_id, idempotency_key
        )
        if existing is not None:
            return existing

        await self._ensure_category(user_id, data.category_id)
        tags = await self._resolve_tags(user_id, data.tag_ids)

        transaction = Transaction(
            user_id=user_id,
            type=data.type,
            amount=data.amount,
            date=data.date,
            category_id=data.category_id,
            comment=data.comment,
            tags=tags,
            idempotency_key=idempotency_key,
        )
        self.transactions.add(transaction)
        await self.uow.flush()
        await self.uow.session.refresh(transaction, attribute_names=["tags"])
        return transaction

    async def delete_last_from_bot(self, user_id: int) -> Transaction:
        transaction = await self.transactions.get_last_bot_transaction(user_id)
        if transaction is None:
            raise NotFoundError("No bot transactions to undo")
        await self.transactions.delete(transaction)
        await self.uow.flush()
        return transaction

    async def delete(self, user_id: int, transaction_id: int) -> None:
        transaction = await self.get(user_id, transaction_id)
        await self.transactions.delete(transaction)
        await self.uow.flush()
