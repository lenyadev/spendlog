from datetime import UTC, datetime

from fastapi import APIRouter, status

from spendlog.core.dependencies import CurrentUserDep, GoalServiceDep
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
async def list_goals(service: GoalServiceDep, user: CurrentUserDep) -> list[GoalRead]:
    goals = await service.list(user.id)
    return [build_goal_read(goal) for goal in goals]


@router.post("", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
async def create_goal(
    data: GoalCreate, service: GoalServiceDep, user: CurrentUserDep
) -> GoalRead:
    goal = await service.create(user.id, data)
    return build_goal_read(goal)


@router.get("/{goal_id}", response_model=GoalRead)
async def get_goal(
    goal_id: int, service: GoalServiceDep, user: CurrentUserDep
) -> GoalRead:
    goal = await service.get(user.id, goal_id)
    return build_goal_read(goal)


@router.put("/{goal_id}", response_model=GoalRead)
async def update_goal(
    goal_id: int,
    data: GoalUpdate,
    service: GoalServiceDep,
    user: CurrentUserDep,
) -> GoalRead:
    goal = await service.update(user.id, goal_id, data)
    return build_goal_read(goal)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(
    goal_id: int, service: GoalServiceDep, user: CurrentUserDep
) -> None:
    await service.delete(user.id, goal_id)


@router.get("/{goal_id}/contributions", response_model=list[ContributionRead])
async def list_contributions(
    goal_id: int, service: GoalServiceDep, user: CurrentUserDep
) -> list[GoalContribution]:
    goal = await service.get(user.id, goal_id)
    return goal.contributions


@router.post(
    "/{goal_id}/contributions",
    response_model=ContributionRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_contribution(
    goal_id: int,
    data: ContributionCreate,
    service: GoalServiceDep,
    user: CurrentUserDep,
) -> GoalContribution:
    return await service.add_contribution(user.id, goal_id, data)


@router.delete(
    "/{goal_id}/contributions/{contribution_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_contribution(
    goal_id: int,
    contribution_id: int,
    service: GoalServiceDep,
    user: CurrentUserDep,
) -> None:
    await service.delete_contribution(user.id, goal_id, contribution_id)
