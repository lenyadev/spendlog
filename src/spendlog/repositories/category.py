from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import Category, Transaction


class CategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int, category_id: int) -> Category | None:
        stmt = select(Category).where(
            Category.user_id == user_id, Category.id == category_id
        )
        return await self.session.scalar(stmt)

    async def get_by_name(self, user_id: int, name: str) -> Category | None:
        stmt = select(Category).where(
            Category.user_id == user_id,
            func.lower(Category.name) == name.strip().lower(),
        )
        return await self.session.scalar(stmt)

    async def list_for_user(self, user_id: int) -> list[Category]:
        stmt = (
            select(Category).where(Category.user_id == user_id).order_by(Category.name)
        )
        return list((await self.session.scalars(stmt)).all())

    async def has_transactions(self, category_id: int) -> bool:
        stmt = (
            select(func.count())
            .select_from(Transaction)
            .where(Transaction.category_id == category_id)
        )
        return (await self.session.scalar(stmt) or 0) > 0

    def add(self, category: Category) -> None:
        self.session.add(category)

    async def delete(self, category: Category) -> None:
        await self.session.delete(category)
