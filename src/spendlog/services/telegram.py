import secrets
from datetime import UTC, datetime, timedelta

from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import (
    BusinessRuleError,
    ForbiddenError,
    NotFoundError,
)
from spendlog.models import Category, TelegramLink, TelegramLinkCode, Transaction
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.telegram import TelegramRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.telegram import (
    WeeklyCategoryBreakdown,
    WeeklySummaryItem,
)
from spendlog.schemas.transaction import TransactionCreate
from spendlog.services.transaction import TransactionService

LINK_CODE_TTL_MINUTES = 10


class TelegramService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.telegram = TelegramRepository(uow.session)
        self.categories = CategoryRepository(uow.session)
        self.transactions_repo = TransactionRepository(uow.session)
        self.transactions = TransactionService(uow)

    async def generate_link_code(self, user_id: int) -> TelegramLinkCode:
        code = secrets.token_hex(3).upper()
        expires_at = datetime.now(UTC) + timedelta(minutes=LINK_CODE_TTL_MINUTES)
        return await self.telegram.create_code(user_id, code, expires_at)

    async def link_chat(
        self, code: str, chat_id: int, username: str | None
    ) -> TelegramLink:
        now = datetime.now(UTC)
        normalized_code = code.strip().upper()
        link_code = await self.telegram.get_valid_code(normalized_code, now)
        if link_code is None:
            raise BusinessRuleError("Invalid or expired link code")

        link = await self.telegram.upsert_link(
            user_id=link_code.user_id,
            chat_id=chat_id,
            username=username,
        )
        await self.telegram.delete_code(link_code.code)
        return link

    async def get_status(self, user_id: int) -> TelegramLink | None:
        return await self.telegram.get_link_by_user_id(user_id)

    async def unlink_by_user(self, user_id: int) -> None:
        deleted = await self.telegram.delete_link_by_user_id(user_id)
        if not deleted:
            raise NotFoundError("Telegram account is not linked")

    async def unlink_by_chat(self, chat_id: int) -> None:
        deleted = await self.telegram.delete_link_by_chat_id(chat_id)
        if not deleted:
            raise NotFoundError("Telegram chat is not linked")

    async def _resolve_user_id(self, chat_id: int) -> int:
        link = await self.telegram.get_link_by_chat_id(chat_id)
        if link is None:
            raise ForbiddenError("Telegram chat is not linked")
        return link.user_id

    async def list_categories(self, chat_id: int) -> list[Category]:
        user_id = await self._resolve_user_id(chat_id)
        return await self.categories.list_for_user(user_id)

    async def create_transaction(
        self,
        chat_id: int,
        data: TransactionCreate,
        idempotency_key: str,
    ) -> Transaction:
        user_id = await self._resolve_user_id(chat_id)
        return await self.transactions.create_from_bot(
            user_id=user_id,
            data=data,
            idempotency_key=idempotency_key,
        )

    async def undo_last_transaction(self, chat_id: int) -> Transaction:
        user_id = await self._resolve_user_id(chat_id)
        return await self.transactions.delete_last_from_bot(user_id)

    async def get_pending_weekly_summaries(
        self, week_key: str
    ) -> list[WeeklySummaryItem]:
        links = await self.telegram.get_links_pending_summary(week_key)
        end = datetime.now(UTC)
        start = end - timedelta(days=7)

        summaries: list[WeeklySummaryItem] = []
        for link in links:
            total = await self.transactions_repo.sum_expenses(link.user_id, start, end)
            by_cat = await self.transactions_repo.expense_by_category(
                link.user_id, start, end
            )
            user_categories = {
                c.id: c.name for c in await self.categories.list_for_user(link.user_id)
            }

            top_categories = [
                WeeklyCategoryBreakdown(
                    category_name=user_categories.get(cat_id, "Без категории"),
                    amount=amount,
                )
                for cat_id, amount in sorted(
                    by_cat.items(), key=lambda x: x[1], reverse=True
                )[:3]
            ]

            summaries.append(
                WeeklySummaryItem(
                    chat_id=link.chat_id,
                    total_spent=total,
                    top_categories=top_categories,
                )
            )
        return summaries

    async def ack_weekly_summary(self, chat_id: int, week_key: str) -> None:
        await self.telegram.ack_weekly_summary(chat_id, week_key)
