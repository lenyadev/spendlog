from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from spendlog import templates
from spendlog.models import Tag, TransactionTemplate
from spendlog.schemas.transaction_template import TemplateCreate, TemplateUpdate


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


async def get(
    session: AsyncSession, user_id: int, template_id: int
) -> TransactionTemplate | None:
    stmt = (
        select(TransactionTemplate)
        .where(
            TransactionTemplate.user_id == user_id,
            TransactionTemplate.id == template_id,
        )
        .options(selectinload(TransactionTemplate.tags))
    )
    return await session.scalar(stmt)


async def get_by_name(
    session: AsyncSession, user_id: int, name: str
) -> TransactionTemplate | None:
    stmt = (
        select(TransactionTemplate)
        .where(
            TransactionTemplate.user_id == user_id,
            func.lower(TransactionTemplate.name)
            == templates.normalize_template_name(name),
        )
        .options(selectinload(TransactionTemplate.tags))
    )
    return await session.scalar(stmt)


async def list_for_user(
    session: AsyncSession, user_id: int
) -> list[TransactionTemplate]:
    stmt = (
        select(TransactionTemplate)
        .where(TransactionTemplate.user_id == user_id)
        .order_by(TransactionTemplate.name)
        .options(selectinload(TransactionTemplate.tags))
    )
    result = await session.scalars(stmt)
    return list(result.all())


async def create(
    session: AsyncSession, user_id: int, data: TemplateCreate
) -> TransactionTemplate:
    clean = templates.validate_template_name(data.name)
    existing = await get_by_name(session, user_id, clean)
    if existing:
        raise ValueError("template already exists")

    tag_ids = templates.normalize_tag_ids(data.tag_ids)
    tags = await _load_user_tags(session, user_id, tag_ids)
    template = TransactionTemplate(
        user_id=user_id,
        name=clean,
        amount=data.amount,
        category_id=data.category_id,
        type=data.type,
        comment=data.comment,
        tags=tags,
    )
    session.add(template)
    try:
        await session.commit()
        await session.refresh(template, attribute_names=["tags"])
    except IntegrityError:
        await session.rollback()
        raise ValueError("template already exists")

    return template


async def update(
    session: AsyncSession, template: TransactionTemplate, data: TemplateUpdate
) -> TransactionTemplate:
    if data.name is not None:
        clean = templates.validate_template_name(data.name)
        existing = await get_by_name(session, template.user_id, clean)
        if existing is not None and existing.id != template.id:
            raise ValueError("template already exists")
        template.name = clean

    if data.amount is not None:
        template.amount = data.amount

    if data.category_id is not None:
        template.category_id = data.category_id

    if data.type is not None:
        template.type = data.type

    if data.comment is not None:
        template.comment = data.comment

    if data.tag_ids is not None:
        tag_ids = templates.normalize_tag_ids(data.tag_ids)
        template.tags = await _load_user_tags(
            session, template.user_id, tag_ids=tag_ids
        )

    try:
        await session.commit()
        await session.refresh(template, attribute_names=["tags"])
    except IntegrityError:
        await session.rollback()
        raise ValueError("template already exists")

    return template


async def delete(session: AsyncSession, template: TransactionTemplate) -> None:
    await session.delete(template)
    await session.commit()
