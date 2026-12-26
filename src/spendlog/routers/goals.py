from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.core.dependencies import CurrentUserDep, SessionDep
from spendlog.crud import goals as goals_crud
from spendlog.domain import goals
from spendlog.models import GoalContribution, SavingsGoal
from spendlog.schemas.goal import (
    ContributionCreate,
    ContributionRead,
    GoalCreate,
    GoalRead,
    GoalUpdate,
)

router = APIRouter(prefix="/goals", tags=["goals"])


async def get_or_404(session: AsyncSession, user_id: int, goal_id: int) -> SavingsGoal:
    goal = await goals_crud.get(session, user_id, goal_id)
    if goal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Goal not found"
        )
    return goal


def build_goal_read(goal: SavingsGoal) -> GoalRead:
    current = goals.calculate_current_amount(goal.contributions)
    today = datetime.now(tz=UTC).date()
    average_rate = goals.calculate_average_rate(goal.contributions, today)

    return GoalRead(
        id=goal.id,
        name=goal.name,
        target_amount=goal.target_amount,
        deadline=goal.deadline,
        created_at=goal.created_at,
        current_amount=current,
        progress_percent=goals.calculate_progress_percent(current, goal.target_amount),
        average_rate=average_rate,
        predicted_completion_date=goals.predict_completion_date(
            current, goal.target_amount, average_rate, today
        ),
        status=goals.determine_status(current, goal.target_amount),
    )


@router.get("", response_model=list[GoalRead])
async def list_goals(session: SessionDep, user: CurrentUserDep) -> list[GoalRead]:
    items = await goals_crud.list_for_user(session, user.id)
    return [build_goal_read(goal) for goal in items]


@router.post("", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
async def create_goal(
    data: GoalCreate, session: SessionDep, user: CurrentUserDep
) -> GoalRead:
    goal = await goals_crud.create(session, user.id, data)
    return build_goal_read(goal)


@router.get("/{goal_id}", response_model=GoalRead)
async def get_goal(goal_id: int, session: SessionDep, user: CurrentUserDep) -> GoalRead:
    goal = await get_or_404(session, user.id, goal_id)
    return build_goal_read(goal)


@router.put("/{goal_id}", response_model=GoalRead)
async def update_goal(
    goal_id: int,
    data: GoalUpdate,
    session: SessionDep,
    user: CurrentUserDep,
) -> GoalRead:
    goal = await get_or_404(session, user.id, goal_id)
    goal = await goals_crud.update(session, goal, data)
    return build_goal_read(goal)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(goal_id: int, session: SessionDep, user: CurrentUserDep) -> None:
    goal = await get_or_404(session, user.id, goal_id)
    await goals_crud.delete(session, goal)


@router.get("/{goal_id}/contributions", response_model=list[ContributionRead])
async def list_contributions(
    goal_id: int, session: SessionDep, user: CurrentUserDep
) -> list[GoalContribution]:
    goal = await get_or_404(session, user.id, goal_id)
    return goal.contributions


@router.post(
    "/{goal_id}/contributions",
    response_model=ContributionRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_contribution(
    goal_id: int,
    data: ContributionCreate,
    session: SessionDep,
    user: CurrentUserDep,
) -> GoalContribution:
    goal = await get_or_404(session, user.id, goal_id)
    return await goals_crud.add_contribution(session, goal, data)


@router.delete(
    "/{goal_id}/contributions/{contribution_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_contribution(
    goal_id: int,
    contribution_id: int,
    session: SessionDep,
    user: CurrentUserDep,
) -> None:
    goal = await get_or_404(session, user.id, goal_id)
    contribution = await goals_crud.get_contribution(session, goal.id, contribution_id)
    if contribution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contribution not found",
        )
    await goals_crud.delete_contribution(session, goal, contribution)
