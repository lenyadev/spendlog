from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.budget import BudgetService


def get_budget_service(uow: UowDep) -> BudgetService:
    return BudgetService(uow)


BudgetServiceDep = Annotated[BudgetService, Depends(get_budget_service)]
