from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int, category_id: int) -> Category | None:
        stmt = select(Category).where(
            Category.user_id == user_id, Category.id == category_id
        )
        return await self.session.scalar(stmt)
