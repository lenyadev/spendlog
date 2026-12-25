from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from spendlog.models import GoalContribution, SavingsGoal
from spendlog.schemas.goal import ContributionCreate, GoalCreate, GoalUpdate


async def get(session: AsyncSession, user_id: int, goal_id: int) -> SavingsGoal | None:
    stmt = (
        select(SavingsGoal)
        .where(SavingsGoal.user_id == user_id, SavingsGoal.id == goal_id)
        .options(selectinload(SavingsGoal.contributions))
    )
    return await session.scalar(stmt)


async def list_for_user(session: AsyncSession, user_id: int) -> list[SavingsGoal]:
    stmt = (
        select(SavingsGoal)
        .where(SavingsGoal.user_id == user_id)
        .options(selectinload(SavingsGoal.contributions))
        .order_by(SavingsGoal.name)
    )
    result = await session.scalars(stmt)
    return list(result.all())


async def create(session: AsyncSession, user_id: int, data: GoalCreate) -> SavingsGoal:
    goal = SavingsGoal(
        user_id=user_id,
        name=data.name,
        target_amount=data.target_amount,
        deadline=data.deadline,
    )
    session.add(goal)
    await session.commit()
    await session.refresh(goal, attribute_names=["contributions"])
    return goal


async def update(
    session: AsyncSession, goal: SavingsGoal, data: GoalUpdate
) -> SavingsGoal:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(goal, key, value)

    await session.commit()
    await session.refresh(goal, attribute_names=["contributions"])
    return goal


async def delete(session: AsyncSession, goal: SavingsGoal) -> None:
    await session.delete(goal)
    await session.commit()


async def add_contribution(
    session: AsyncSession, goal: SavingsGoal, data: ContributionCreate
) -> GoalContribution:
    current = sum((c.amount for c in goal.contributions), Decimal("0.00"))
    if current + data.amount < 0:
        raise ValueError("insufficient funds")
    if data.amount == 0:
        raise ValueError("amount cannot be zero")

    contribution = GoalContribution(
        goal_id=goal.id,
        amount=data.amount,
        date=data.date,
        comment=data.comment,
    )
    session.add(contribution)
    await session.commit()
    await session.refresh(contribution)
    await session.refresh(goal, attribute_names=["contributions"])
    return contribution


async def get_contribution(
    session: AsyncSession, goal_id: int, contribution_id: int
) -> GoalContribution | None:
    stmt = select(GoalContribution).where(
        GoalContribution.goal_id == goal_id,
        GoalContribution.id == contribution_id,
    )
    return await session.scalar(stmt)


async def delete_contribution(
    session: AsyncSession, goal: SavingsGoal, contribution: GoalContribution
) -> None:
    current = sum((c.amount for c in goal.contributions), Decimal("0.00"))
    if current - contribution.amount < 0:
        raise ValueError("insufficient funds")

    await session.delete(contribution)
    await session.commit()
    await session.refresh(goal, attribute_names=["contributions"])
