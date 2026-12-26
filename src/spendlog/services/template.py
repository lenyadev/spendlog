from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)
from spendlog.domain.templates import normalize_tag_ids, validate_template_name
from spendlog.models import Tag, TransactionTemplate
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.tag import TagRepository
from spendlog.repositories.template import TemplateRepository
from spendlog.schemas.transaction_template import TemplateCreate, TemplateUpdate


class TemplateService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.templates = TemplateRepository(uow.session)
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

    async def list(self, user_id: int) -> list[TransactionTemplate]:
        return await self.templates.list_for_user(user_id)

    async def get(self, user_id: int, template_id: int) -> TransactionTemplate:
        template = await self.templates.get(user_id, template_id)
        if template is None:
            raise NotFoundError("Template not found")
        return template

    async def create(self, user_id: int, data: TemplateCreate) -> TransactionTemplate:
        await self._ensure_category(user_id, data.category_id)

        clean = validate_template_name(data.name)
        existing = await self.templates.get_by_name(user_id, clean)
        if existing is not None:
            raise ConflictError("template already exists")

        tags = await self._resolve_tags(user_id, data.tag_ids)

        template = TransactionTemplate(
            user_id=user_id,
            name=clean,
            amount=data.amount,
            category_id=data.category_id,
            type=data.type,
            comment=data.comment,
            tags=tags,
        )
        self.templates.add(template)
        await self.uow.flush()
        await self.uow.session.refresh(template, attribute_names=["tags"])
        return template

    async def update(
        self, user_id: int, template_id: int, data: TemplateUpdate
    ) -> TransactionTemplate:
        template = await self.get(user_id, template_id)

        if data.name is not None:
            clean = validate_template_name(data.name)
            existing = await self.templates.get_by_name(user_id, clean)
            if existing is not None and existing.id != template.id:
                raise ConflictError("template already exists")
            template.name = clean

        if data.category_id is not None:
            await self._ensure_category(user_id, data.category_id)
            template.category_id = data.category_id

        if data.amount is not None:
            template.amount = data.amount

        if data.type is not None:
            template.type = data.type

        if data.comment is not None:
            template.comment = data.comment

        if data.tag_ids is not None:
            template.tags = await self._resolve_tags(user_id, data.tag_ids)

        await self.uow.flush()
        await self.uow.session.refresh(template, attribute_names=["tags"])
        return template

    async def delete(self, user_id: int, template_id: int) -> None:
        template = await self.get(user_id, template_id)
        await self.templates.delete(template)
        await self.uow.flush()
