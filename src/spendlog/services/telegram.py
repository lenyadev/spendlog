import secrets
from datetime import UTC, datetime, timedelta

from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import BusinessRuleError, ForbiddenError, NotFoundError
from spendlog.models import TelegramLink, TelegramLinkCode, User
from spendlog.repositories.telegram import TelegramRepository
from spendlog.repositories.user import UserRepository
from spendlog.schemas.telegram import TelegramNotificationSettingsUpdate

LINK_CODE_TTL_MINUTES = 10


class TelegramService:
    """Базовый сервис привязки Telegram-чата и настроек уведомлений."""

    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.telegram = TelegramRepository(uow.session)
        self.users = UserRepository(uow.session)

    async def resolve_user_id(self, chat_id: int) -> int:
        link = await self.telegram.get_link_by_chat_id(chat_id)
        if link is None:
            raise ForbiddenError("Telegram chat is not linked")
        return link.user_id

    async def resolve_user(self, chat_id: int) -> User:
        user_id = await self.resolve_user_id(chat_id)
        user = await self.users.get_by_id(user_id)
        if user is None:
            raise ForbiddenError("User not found")
        return user

    async def get_user_timezone(self, chat_id: int) -> str:
        user = await self.resolve_user(chat_id)
        return user.timezone

    async def generate_link_code(self, user_id: int) -> TelegramLinkCode:
        code = secrets.token_hex(3).upper()
        expires_at = datetime.now(UTC) + timedelta(minutes=LINK_CODE_TTL_MINUTES)
        return await self.telegram.create_code(user_id, code, expires_at)

    async def link_chat(
        self, code: str, chat_id: int, username: str | None
    ) -> TelegramLink:
        now = datetime.now(UTC)
        link_code = await self.telegram.get_valid_code(code.strip().upper(), now)
        if link_code is None:
            raise BusinessRuleError("Invalid or expired link code")

        link = await self.telegram.upsert_link(
            user_id=link_code.user_id, chat_id=chat_id, username=username
        )
        await self.telegram.delete_code(link_code.code)
        return link

    async def get_status(self, user_id: int) -> TelegramLink | None:
        return await self.telegram.get_link_by_user_id(user_id)

    async def unlink_by_user(self, user_id: int) -> None:
        if not await self.telegram.delete_link_by_user_id(user_id):
            raise NotFoundError("Telegram account is not linked")

    async def unlink_by_chat(self, chat_id: int) -> None:
        if not await self.telegram.delete_link_by_chat_id(chat_id):
            raise NotFoundError("Telegram chat is not linked")

    async def get_notification_settings(
        self, user_id: int
    ) -> tuple[User, TelegramLink]:
        user = await self.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError("User not found")
        link = await self.telegram.get_link_by_user_id(user_id)
        if link is None:
            raise NotFoundError("Telegram account is not linked")
        return user, link

    async def update_notification_settings(
        self, user_id: int, data: TelegramNotificationSettingsUpdate
    ) -> tuple[User, TelegramLink]:
        user, link = await self.get_notification_settings(user_id)
        if data.timezone is not None:
            user.timezone = data.timezone
        for field_name in (
            "notify_time",
            "daily_summary_enabled",
            "weekly_summary_enabled",
            "empty_day_reminder_enabled",
            "recurring_reminder_enabled",
            "limit_warning_enabled",
        ):
            val = getattr(data, field_name)
            if val is not None:
                setattr(link, field_name, val)
        await self.uow.flush()
        return user, link
