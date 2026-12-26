from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from spendlog.models import GoalContribution, SavingsGoal


class GoalRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int, goal_id: int) -> SavingsGoal | None:
        stmt = (
            select(SavingsGoal)
            .where(SavingsGoal.user_id == user_id, SavingsGoal.id == goal_id)
            .options(selectinload(SavingsGoal.contributions))
        )
        return await self.session.scalar(stmt)

    async def list_for_user(self, user_id: int) -> list[SavingsGoal]:
        stmt = (
            select(SavingsGoal)
            .where(SavingsGoal.user_id == user_id)
            .options(selectinload(SavingsGoal.contributions))
            .order_by(SavingsGoal.name)
        )
        return list((await self.session.scalars(stmt)).all())

    def add(self, goal: SavingsGoal) -> None:
        self.session.add(goal)

    async def delete(self, goal: SavingsGoal) -> None:
        await self.session.delete(goal)

    async def get_contribution(
        self, goal_id: int, contribution_id: int
    ) -> GoalContribution | None:
        stmt = select(GoalContribution).where(
            GoalContribution.goal_id == goal_id,
            GoalContribution.id == contribution_id,
        )
        return await self.session.scalar(stmt)

    def add_contribution(self, contribution: GoalContribution) -> None:
        self.session.add(contribution)

    async def delete_contribution(self, contribution: GoalContribution) -> None:
        await self.session.delete(contribution)
