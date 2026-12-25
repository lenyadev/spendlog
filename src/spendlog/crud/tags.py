from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog import tags
from spendlog.models import Tag


async def get(session: AsyncSession, user_id: int, tag_id: int) -> Tag | None:
    stmt = select(Tag).where(Tag.user_id == user_id, Tag.id == tag_id)
    return await session.scalar(stmt)


async def get_by_name(session: AsyncSession, user_id: int, name: str) -> Tag | None:
    stmt = select(Tag).where(
        Tag.user_id == user_id, func.lower(Tag.name) == tags.normalize_tag_name(name)
    )
    return await session.scalar(stmt)


async def list_for_user(session: AsyncSession, user_id: int) -> list[Tag]:
    stmt = select(Tag).where(Tag.user_id == user_id).order_by(Tag.name)
    result = await session.scalars(stmt)
    return list(result.all())


async def create(session: AsyncSession, user_id: int, name: str) -> Tag:
    clean = tags.validate_tag_name(name)
    existing = await get_by_name(session, user_id, clean)
    if existing:
        raise ValueError("tag already exists")

    tag = Tag(user_id=user_id, name=clean)
    session.add(tag)
    try:
        await session.commit()
        await session.refresh(tag)
    except IntegrityError:
        await session.rollback()
        raise ValueError("tag already exists") from None
    return tag


async def update(session: AsyncSession, tag: Tag, name: str) -> Tag:
    clean = tags.validate_tag_name(name)
    existing = await get_by_name(session, tag.user_id, clean)
    if existing is not None and existing.id != tag.id:
        raise ValueError("tag already exists")

    tag.name = clean
    try:
        await session.commit()
        await session.refresh(tag)
    except IntegrityError:
        await session.rollback()
        raise ValueError("tag already exists") from None
    return tag


async def delete(session: AsyncSession, tag: Tag) -> None:
    await session.delete(tag)
    await session.commit()
