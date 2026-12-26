from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from spendlog.models import RecurringPayment


class RecurringPaymentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int, recurring_id: int) -> RecurringPayment | None:
        stmt = (
            select(RecurringPayment)
            .where(
                RecurringPayment.user_id == user_id,
                RecurringPayment.id == recurring_id,
            )
            .options(selectinload(RecurringPayment.tags))
        )
        return await self.session.scalar(stmt)

    async def list_for_user(self, user_id: int) -> list[RecurringPayment]:
        stmt = (
            select(RecurringPayment)
            .where(RecurringPayment.user_id == user_id)
            .options(selectinload(RecurringPayment.tags))
            .order_by(RecurringPayment.name)
        )
        return list((await self.session.scalars(stmt)).all())

    def add(self, recurring: RecurringPayment) -> None:
        self.session.add(recurring)

    async def delete(self, recurring: RecurringPayment) -> None:
        await self.session.delete(recurring)

    async def get_due_ids(self, today: date) -> list[int]:
        stmt = select(RecurringPayment.id).where(
            RecurringPayment.is_active.is_(True),
            RecurringPayment.next_due_date <= today,
        )
        return list((await self.session.scalars(stmt)).all())

    async def get_for_worker(self, recurring_id: int) -> RecurringPayment | None:
        stmt = (
            select(RecurringPayment)
            .where(
                RecurringPayment.id == recurring_id,
                RecurringPayment.is_active.is_(True),
            )
            .options(selectinload(RecurringPayment.tags))
            .with_for_update()
        )
        return await self.session.scalar(stmt)
