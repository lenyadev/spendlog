from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from spendlog.domain.templates import normalize_template_name
from spendlog.models import TransactionTemplate


class TemplateRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int, template_id: int) -> TransactionTemplate | None:
        stmt = (
            select(TransactionTemplate)
            .where(
                TransactionTemplate.user_id == user_id,
                TransactionTemplate.id == template_id,
            )
            .options(selectinload(TransactionTemplate.tags))
        )
        return await self.session.scalar(stmt)

    async def get_by_name(self, user_id: int, name: str) -> TransactionTemplate | None:
        stmt = (
            select(TransactionTemplate)
            .where(
                TransactionTemplate.user_id == user_id,
                func.lower(TransactionTemplate.name) == normalize_template_name(name),
            )
            .options(selectinload(TransactionTemplate.tags))
        )
        return await self.session.scalar(stmt)

    async def list_for_user(self, user_id: int) -> list[TransactionTemplate]:
        stmt = (
            select(TransactionTemplate)
            .where(TransactionTemplate.user_id == user_id)
            .order_by(TransactionTemplate.name)
            .options(selectinload(TransactionTemplate.tags))
        )
        return list((await self.session.scalars(stmt)).all())

    def add(self, template: TransactionTemplate) -> None:
        self.session.add(template)

    async def delete(self, template: TransactionTemplate) -> None:
        await self.session.delete(template)
