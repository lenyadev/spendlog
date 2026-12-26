from datetime import UTC, date, datetime

from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import (
    BusinessRuleError,
    NotFoundError,
)
from spendlog.domain.recurring import advance_due_date, next_occurrence
from spendlog.domain.tags import normalize_tag_ids
from spendlog.models import RecurringPayment, Tag
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.recurring_payment import RecurringPaymentRepository
from spendlog.repositories.tag import TagRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.recurring_payment import (
    RecurringPaymentCreate,
    RecurringPaymentUpdate,
)
from spendlog.services.transaction import TransactionService


class RecurringPaymentService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.recurring = RecurringPaymentRepository(uow.session)
        self.transactions = TransactionRepository(uow.session)
        self.categories = CategoryRepository(uow.session)
        self.tags = TagRepository(uow.session)
        self.transaction_service = TransactionService(uow)

    async def _ensure_category(self, user_id: int, category_id: int) -> None:
        if await self.categories.get(user_id, category_id) is None:
            raise NotFoundError("Category not found")

    async def _resolve_tags(self, user_id: int, tag_ids: list[int]) -> list[Tag]:
        normalized = normalize_tag_ids(tag_ids)
        tags = await self.tags.get_by_ids(user_id, normalized)
        if len(tags) != len(normalized):
            raise BusinessRuleError("tag not found")
        return tags

    async def list(self, user_id: int) -> list[RecurringPayment]:
        return await self.recurring.list_for_user(user_id)

    async def get(self, user_id: int, recurring_id: int) -> RecurringPayment:
        recurring = await self.recurring.get(user_id, recurring_id)
        if recurring is None:
            raise NotFoundError("Recurring payment not found")
        return recurring

    async def create(
        self, user_id: int, data: RecurringPaymentCreate
    ) -> RecurringPayment:
        await self._ensure_category(user_id, data.category_id)
        tags = await self._resolve_tags(user_id, data.tag_ids)

        recurring = RecurringPayment(
            user_id=user_id,
            name=data.name,
            amount=data.amount,
            category_id=data.category_id,
            type=data.type,
            comment=data.comment,
            frequency=data.frequency,
            next_due_date=data.next_due_date,
            day_of_month=data.next_due_date.day,
            is_active=True,
            tags=tags,
        )
        self.recurring.add(recurring)
        await self.uow.flush()
        await self.uow.session.refresh(recurring, attribute_names=["tags"])
        return recurring

    async def update(
        self, user_id: int, recurring_id: int, data: RecurringPaymentUpdate
    ) -> RecurringPayment:
        recurring = await self.get(user_id, recurring_id)

        if data.name is not None:
            recurring.name = data.name
        if data.amount is not None:
            recurring.amount = data.amount
        if data.category_id is not None:
            await self._ensure_category(user_id, data.category_id)
            recurring.category_id = data.category_id
        if data.type is not None:
            recurring.type = data.type
        if data.comment is not None:
            recurring.comment = data.comment
        if data.frequency is not None:
            recurring.frequency = data.frequency
        if data.next_due_date is not None:
            recurring.next_due_date = data.next_due_date
            recurring.day_of_month = data.next_due_date.day
        if data.is_active is not None:
            if data.is_active and not recurring.is_active:
                today = datetime.now(UTC).date()
                recurring.next_due_date = next_occurrence(
                    today,
                    recurring.next_due_date,
                    recurring.frequency,
                    recurring.day_of_month,
                )
            recurring.is_active = data.is_active
        if data.tag_ids is not None:
            recurring.tags = await self._resolve_tags(user_id, data.tag_ids)

        await self.uow.flush()
        await self.uow.session.refresh(recurring, attribute_names=["tags"])
        return recurring

    async def delete(self, user_id: int, recurring_id: int) -> None:
        recurring = await self.get(user_id, recurring_id)
        await self.recurring.delete(recurring)
        await self.uow.flush()

    async def process_due(self, recurring_id: int, today: date) -> int:
        recurring = await self.recurring.get_for_worker(recurring_id)
        if recurring is None:
            return 0

        created = 0
        while recurring.next_due_date <= today:
            due_date = recurring.next_due_date
            already_exists = await self.transactions.exists_for_recurring(
                recurring.id, due_date
            )
            if not already_exists:
                await self.transaction_service.create_from_recurring(
                    recurring.user_id, recurring, due_date
                )
                created += 1
            recurring.next_due_date = advance_due_date(
                recurring.next_due_date,
                recurring.frequency,
                recurring.day_of_month,
            )
            recurring.last_run_at = datetime.now(UTC)
            await self.uow.flush()

        return created
