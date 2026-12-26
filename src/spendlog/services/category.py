from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import ConflictError, NotFoundError
from spendlog.models import Category
from spendlog.repositories.category import CategoryRepository
from spendlog.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.categories = CategoryRepository(uow.session)

    async def list(self, user_id: int) -> list[Category]:
        return await self.categories.list_for_user(user_id)

    async def get(self, user_id: int, category_id: int) -> Category:
        category = await self.categories.get(user_id, category_id)
        if category is None:
            raise NotFoundError("Category not found")
        return category

    async def create(self, user_id: int, data: CategoryCreate) -> Category:
        clean = data.name.strip()
        if await self.categories.get_by_name(user_id, clean) is not None:
            raise ConflictError("category already exists")

        category = Category(
            user_id=user_id,
            name=clean,
            group=data.group,
            icon=data.icon,
        )
        self.categories.add(category)
        await self.uow.flush()
        return category

    async def update(
        self, user_id: int, category_id: int, data: CategoryUpdate
    ) -> Category:
        category = await self.get(user_id, category_id)
        update_data = data.model_dump(exclude_unset=True)

        if "name" in update_data:
            clean = update_data["name"].strip()
            existing = await self.categories.get_by_name(user_id, clean)
            if existing is not None and existing.id != category.id:
                raise ConflictError("category already exists")
            category.name = clean

        if "group" in update_data:
            category.group = update_data["group"]

        if "icon" in update_data:
            category.icon = update_data["icon"]

        await self.uow.flush()
        return category

    async def delete(self, user_id: int, category_id: int) -> None:
        category = await self.get(user_id, category_id)
        if await self.categories.has_transactions(category.id):
            raise ConflictError("Cannot delete category with transactions")
        await self.categories.delete(category)
        await self.uow.flush()
