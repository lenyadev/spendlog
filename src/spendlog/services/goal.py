from decimal import Decimal

from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import BusinessRuleError, NotFoundError
from spendlog.models import GoalContribution, SavingsGoal
from spendlog.repositories.goal import GoalRepository
from spendlog.schemas.goal import (
    ContributionCreate,
    GoalCreate,
    GoalUpdate,
)


class GoalService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.goals = GoalRepository(uow.session)

    async def list(self, user_id: int) -> list[SavingsGoal]:
        return await self.goals.list_for_user(user_id)

    async def get(self, user_id: int, goal_id: int) -> SavingsGoal:
        goal = await self.goals.get(user_id, goal_id)
        if goal is None:
            raise NotFoundError("Goal not found")
        return goal

    async def create(self, user_id: int, data: GoalCreate) -> SavingsGoal:
        goal = SavingsGoal(
            user_id=user_id,
            name=data.name,
            target_amount=data.target_amount,
            deadline=data.deadline,
        )
        self.goals.add(goal)
        await self.uow.flush()
        await self.uow.session.refresh(goal, attribute_names=["contributions"])
        return goal

    async def update(self, user_id: int, goal_id: int, data: GoalUpdate) -> SavingsGoal:
        goal = await self.get(user_id, goal_id)
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(goal, key, value)

        await self.uow.flush()
        await self.uow.session.refresh(goal, attribute_names=["contributions"])
        return goal

    async def delete(self, user_id: int, goal_id: int) -> None:
        goal = await self.get(user_id, goal_id)
        await self.goals.delete(goal)
        await self.uow.flush()

    def _current(self, goal: SavingsGoal) -> Decimal:
        return sum((c.amount for c in goal.contributions), Decimal(0))

    async def add_contribution(
        self, user_id: int, goal_id: int, data: ContributionCreate
    ) -> GoalContribution:
        if data.amount == 0:
            raise BusinessRuleError("amount cannot be zero")

        goal = await self.get(user_id, goal_id)
        if self._current(goal) + data.amount < 0:
            raise BusinessRuleError("insufficient funds")

        contribution = GoalContribution(
            goal_id=goal.id,
            amount=data.amount,
            date=data.date,
            comment=data.comment,
        )
        self.goals.add_contribution(contribution)
        await self.uow.flush()
        await self.uow.session.refresh(goal, attribute_names=["contributions"])
        return contribution

    async def delete_contribution(
        self, user_id: int, goal_id: int, contribution_id: int
    ) -> None:
        goal = await self.get(user_id, goal_id)
        contribution = await self.goals.get_contribution(goal.id, contribution_id)
        if contribution is None:
            raise NotFoundError("Contribution not found")

        if self._current(goal) - contribution.amount < 0:
            raise BusinessRuleError("insufficient funds")

        await self.goals.delete_contribution(contribution)
        await self.uow.flush()
        await self.uow.session.refresh(goal, attribute_names=["contributions"])
