from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import ConflictError, NotFoundError
from spendlog.domain.tags import validate_tag_name
from spendlog.models import Tag
from spendlog.repositories.tag import TagRepository


class TagService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.tags = TagRepository(uow.session)

    async def list(self, user_id: int) -> list[Tag]:
        return await self.tags.list_for_user(user_id)

    async def get(self, user_id: int, tag_id: int) -> Tag:
        tag = await self.tags.get(user_id, tag_id)
        if tag is None:
            raise NotFoundError("Tag not found")
        return tag

    async def create(self, user_id: int, name: str) -> Tag:
        clean = validate_tag_name(name)
        existing = await self.tags.get_by_name(user_id, clean)
        if existing is not None:
            raise ConflictError("tag already exists")

        tag = await self.tags.create(user_id, clean)
        await self.uow.flush()
        return tag

    async def update(self, user_id: int, tag_id: int, name: str) -> Tag:
        tag = await self.get(user_id, tag_id)
        clean = validate_tag_name(name)

        existing = await self.tags.get_by_name(user_id, clean)
        if existing is not None and existing.id != tag.id:
            raise ConflictError("tag already exists")

        tag.name = clean
        await self.uow.flush()
        return tag

    async def delete(self, user_id: int, tag_id: int) -> None:
        tag = await self.get(user_id, tag_id)
        await self.tags.delete(tag)
        await self.uow.flush()
