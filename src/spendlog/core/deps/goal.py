from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.goal import GoalService


def get_goal_service(uow: UowDep) -> GoalService:
    return GoalService(uow)


GoalServiceDep = Annotated[GoalService, Depends(get_goal_service)]
