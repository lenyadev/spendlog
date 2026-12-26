from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.domain.tags import normalize_tag_name
from spendlog.models import Tag


class TagRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int, tag_id: int) -> Tag | None:
        stmt = select(Tag).where(Tag.user_id == user_id, Tag.id == tag_id)
        return await self.session.scalar(stmt)

    async def get_by_name(self, user_id: int, name: str) -> Tag | None:
        stmt = select(Tag).where(
            Tag.user_id == user_id,
            func.lower(Tag.name) == normalize_tag_name(name),
        )
        return await self.session.scalar(stmt)

    async def get_by_ids(self, user_id: int, tag_ids: list[int]) -> list[Tag]:
        if not tag_ids:
            return []
        stmt = select(Tag).where(Tag.user_id == user_id, Tag.id.in_(tag_ids))
        return list((await self.session.scalars(stmt)).all())

    async def list_for_user(self, user_id: int) -> list[Tag]:
        stmt = select(Tag).where(Tag.user_id == user_id).order_by(Tag.name)
        return list((await self.session.scalars(stmt)).all())

    async def create(self, user_id: int, name: str) -> Tag:
        tag = Tag(user_id=user_id, name=name)
        self.session.add(tag)
        return tag

    def add(self, tag: Tag) -> None:
        self.session.add(tag)

    async def delete(self, tag: Tag) -> None:
        await self.session.delete(tag)
