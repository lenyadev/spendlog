from datetime import UTC, datetime
from decimal import Decimal

import pytest

from spendlog.domain.exceptions import BusinessRuleError, NotFoundError
from spendlog.schemas.goal import ContributionCreate, GoalCreate, GoalUpdate
from spendlog.services.goal import GoalService


def make_goal(**overrides) -> GoalCreate:
    data = {"name": "Отпуск", "target_amount": Decimal("100000.00")} | overrides
    return GoalCreate(**data)


def make_contribution(amount: str, day: int = 1) -> ContributionCreate:
    return ContributionCreate(
        amount=Decimal(amount),
        date=datetime(2026, 11, day, 12, tzinfo=UTC),
    )


# create / get / list


async def test_create_goal(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    assert goal.name == "Отпуск"
    assert goal.target_amount == Decimal("100000.00")
    assert goal.contributions == []
    assert goal.user_id == user.id


async def test_create_goal_with_deadline(goal_service: GoalService, user):
    deadline = datetime(2027, 6, 1, tzinfo=UTC)
    goal = await goal_service.create(user.id, make_goal(deadline=deadline))
    assert goal.deadline == deadline


async def test_get_goal(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    found = await goal_service.get(user.id, goal.id)
    assert found.id == goal.id


async def test_get_goal_foreign_user_raises(
    goal_service: GoalService, other_user, user
):
    goal = await goal_service.create(user.id, make_goal())
    with pytest.raises(NotFoundError, match="Goal not found"):
        await goal_service.get(other_user.id, goal.id)


async def test_get_goal_nonexistent_raises(goal_service: GoalService, user):
    with pytest.raises(NotFoundError):
        await goal_service.get(user.id, 999999)


async def test_list_goals_returns_only_own(goal_service: GoalService, user, other_user):
    await goal_service.create(user.id, make_goal(name="A"))
    await goal_service.create(other_user.id, make_goal(name="B"))

    goals = await goal_service.list(user.id)
    assert [g.name for g in goals] == ["A"]


async def test_list_goals_sorted_by_name(goal_service: GoalService, user):
    await goal_service.create(user.id, make_goal(name="coffee"))
    await goal_service.create(user.id, make_goal(name="auto"))
    await goal_service.create(user.id, make_goal(name="salary"))

    goals = await goal_service.list(user.id)
    assert [g.name for g in goals] == ["auto", "coffee", "salary"]


# update


async def test_update_goal_name(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    updated = await goal_service.update(user.id, goal.id, GoalUpdate(name="Новое"))
    assert updated.name == "Новое"


async def test_update_goal_target_amount(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    updated = await goal_service.update(
        user.id, goal.id, GoalUpdate(target_amount=Decimal("50000.00"))
    )
    assert updated.target_amount == Decimal("50000.00")


async def test_update_goal_foreign_user_raises(
    goal_service: GoalService, other_user, user
):
    goal = await goal_service.create(user.id, make_goal())
    with pytest.raises(NotFoundError):
        await goal_service.update(other_user.id, goal.id, GoalUpdate(name="X"))


# delete


async def test_delete_goal(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    await goal_service.delete(user.id, goal.id)
    with pytest.raises(NotFoundError):
        await goal_service.get(user.id, goal.id)


async def test_delete_goal_foreign_user_raises(
    goal_service: GoalService, other_user, user
):
    goal = await goal_service.create(user.id, make_goal())
    with pytest.raises(NotFoundError):
        await goal_service.delete(other_user.id, goal.id)


# contributions


async def test_add_contribution(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    contribution = await goal_service.add_contribution(
        user.id, goal.id, make_contribution("50.00")
    )
    assert contribution.amount == Decimal("50.00")


async def test_add_contribution_zero_raises(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    with pytest.raises(BusinessRuleError, match="cannot be zero"):
        await goal_service.add_contribution(user.id, goal.id, make_contribution("0"))


async def test_add_negative_contribution_exceeds_current_raises(
    goal_service: GoalService, user
):
    goal = await goal_service.create(user.id, make_goal())
    with pytest.raises(BusinessRuleError, match="insufficient funds"):
        await goal_service.add_contribution(
            user.id, goal.id, make_contribution("-10.00")
        )


async def test_add_negative_contribution_within_current(
    goal_service: GoalService, user
):
    goal = await goal_service.create(user.id, make_goal())
    await goal_service.add_contribution(
        user.id, goal.id, make_contribution("100.00", day=1)
    )
    contribution = await goal_service.add_contribution(
        user.id, goal.id, make_contribution("-30.00", day=2)
    )
    assert contribution.amount == Decimal("-30.00")


async def test_add_contribution_foreign_goal_raises(
    goal_service: GoalService, other_user, user
):
    goal = await goal_service.create(user.id, make_goal())
    with pytest.raises(NotFoundError):
        await goal_service.add_contribution(
            other_user.id, goal.id, make_contribution("50.00")
        )


async def test_delete_contribution(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    contribution = await goal_service.add_contribution(
        user.id, goal.id, make_contribution("50.00")
    )
    await goal_service.delete_contribution(user.id, goal.id, contribution.id)
    found = await goal_service.get(user.id, goal.id)
    assert found.contributions == []


async def test_delete_contribution_nonexistent_raises(goal_service: GoalService, user):
    goal = await goal_service.create(user.id, make_goal())
    with pytest.raises(NotFoundError, match="Contribution not found"):
        await goal_service.delete_contribution(user.id, goal.id, 999999)


async def test_delete_contribution_would_go_negative_raises(
    goal_service: GoalService, user
):
    goal = await goal_service.create(user.id, make_goal())
    c1 = await goal_service.add_contribution(
        user.id, goal.id, make_contribution("100.00", day=1)
    )
    await goal_service.add_contribution(
        user.id, goal.id, make_contribution("-80.00", day=2)
    )
    # current = 20; removing c1 (100) would make current -80

    with pytest.raises(BusinessRuleError, match="insufficient funds"):
        await goal_service.delete_contribution(user.id, goal.id, c1.id)
