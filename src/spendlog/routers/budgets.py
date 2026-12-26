from typing import Annotated

from fastapi import APIRouter, Query, status

from spendlog.core.dependencies import BudgetServiceDep, CurrentUserDep
from spendlog.models.budget_limit import LimitPeriodType
from spendlog.schemas.budget import (
    BudgetLimitItem,
    BudgetLimitUpsert,
    BudgetsOverview,
    CustomBudgetLimitCreate,
)

router = APIRouter(prefix="/budgets", tags=["budgets"])

MonthQuery = Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]


@router.get("", response_model=BudgetsOverview)
async def get_budgets_overview(
    service: BudgetServiceDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
) -> BudgetsOverview:
    return await service.get_overview(user, month)


@router.put("/overall", response_model=BudgetLimitItem)
async def update_budget_limit_item(
    data: BudgetLimitUpsert,
    service: BudgetServiceDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
) -> BudgetLimitItem:
    return await service.upsert_overall(user, data, month)


@router.put("/categories/{category_id}", response_model=BudgetLimitItem)
async def update_category_limit(
    category_id: int,
    data: BudgetLimitUpsert,
    service: BudgetServiceDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
) -> BudgetLimitItem:
    return await service.upsert_category(user, category_id, data, month)


@router.delete("/overall", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget_limit(
    service: BudgetServiceDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
    period_type: LimitPeriodType = LimitPeriodType.MONTH,
) -> None:
    await service.delete_overall(user, month, period_type)


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category_limit(
    category_id: int,
    service: BudgetServiceDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
    period_type: LimitPeriodType = LimitPeriodType.MONTH,
) -> None:
    await service.delete_category(user, category_id, month, period_type)


@router.post(
    "/custom", response_model=BudgetLimitItem, status_code=status.HTTP_201_CREATED
)
async def create_custom_limit(
    data: CustomBudgetLimitCreate,
    service: BudgetServiceDep,
    user: CurrentUserDep,
) -> BudgetLimitItem:
    return await service.create_custom(user, data)


@router.delete("/{limit_id:int}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget_limit_by_id(
    limit_id: int,
    service: BudgetServiceDep,
    user: CurrentUserDep,
) -> None:
    await service.delete_by_id(user, limit_id)
