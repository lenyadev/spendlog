from datetime import datetime

from sqlalchemy import delete, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import TelegramLink, TelegramLinkCode


class TelegramRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_code(
        self, user_id: int, code: str, expires_at: datetime
    ) -> TelegramLinkCode:
        _ = await self.session.execute(
            delete(TelegramLinkCode).where(TelegramLinkCode.user_id == user_id)
        )
        link_code = TelegramLinkCode(code=code, user_id=user_id, expires_at=expires_at)
        self.session.add(link_code)
        await self.session.flush()
        return link_code

    async def get_valid_code(self, code: str, now: datetime) -> TelegramLinkCode | None:
        stmt = select(TelegramLinkCode).where(
            TelegramLinkCode.code == code, TelegramLinkCode.expires_at > now
        )
        return await self.session.scalar(stmt)

    async def delete_code(self, code: str) -> None:
        _ = await self.session.execute(
            delete(TelegramLinkCode).where(TelegramLinkCode.code == code)
        )

    async def upsert_link(
        self, user_id: int, chat_id: int, username: str | None
    ) -> TelegramLink:
        # Удаляем возможную старую привязку этого chat_id к другому user_id,
        # чтобы не упасть на UniqueConstraint по chat_id при перепривязке
        _ = await self.session.execute(
            delete(TelegramLink).where(
                TelegramLink.chat_id == chat_id,
                TelegramLink.user_id != user_id,
            )
        )
        existing = await self.get_link_by_user_id(user_id)
        if existing is not None:
            existing.chat_id = chat_id
            existing.username = username
            await self.session.flush()
            return existing

        link = TelegramLink(user_id=user_id, chat_id=chat_id, username=username)
        self.session.add(link)
        await self.session.flush()
        return link

    async def get_link_by_chat_id(self, chat_id: int) -> TelegramLink | None:
        stmt = select(TelegramLink).where(TelegramLink.chat_id == chat_id)
        return await self.session.scalar(stmt)

    async def get_link_by_user_id(self, user_id: int) -> TelegramLink | None:
        stmt = select(TelegramLink).where(TelegramLink.user_id == user_id)
        return await self.session.scalar(stmt)

    async def delete_link_by_chat_id(self, chat_id: int) -> bool:
        stmt = (
            delete(TelegramLink)
            .where(TelegramLink.chat_id == chat_id)
            .returning(TelegramLink.id)
        )
        deleted_id = await self.session.scalar(stmt)
        return deleted_id is not None

    async def delete_link_by_user_id(self, user_id: int) -> bool:
        stmt = (
            delete(TelegramLink)
            .where(TelegramLink.user_id == user_id)
            .returning(TelegramLink.id)
        )
        deleted_id = await self.session.scalar(stmt)
        return deleted_id is not None

    async def get_links_pending_summary(self, week_key: str) -> list[TelegramLink]:
        stmt = select(TelegramLink).where(
            or_(
                TelegramLink.last_weekly_summary_key.is_(None),
                TelegramLink.last_weekly_summary_key != week_key,
            )
        )
        return list((await self.session.scalars(stmt)).all())

    async def ack_weekly_summary(self, chat_id: int, week_key: str) -> None:
        _ = await self.session.execute(
            update(TelegramLink)
            .where(TelegramLink.chat_id == chat_id)
            .values(last_weekly_summary_key=week_key)
        )
