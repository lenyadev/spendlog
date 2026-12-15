from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from spendlog.budget import calc_usage, month_bounds
from spendlog.crud import budget_limit as budget_crud
from spendlog.crud import category as category_crud
from spendlog.crud import transaction as transaction_crud
from spendlog.dependencies import CurrentUserDep, SessionDep
from spendlog.models import BudgetLimit
from spendlog.schemas.budget import BudgetLimitItem, BudgetLimitUpsert, BudgetsOverview
from spendlog.settings import get_settings

router = APIRouter(prefix="/budgets", tags=["budgets"])

MonthQuery = Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]


def _to_item(
    limit: BudgetLimit, category_name: str | None, spent: Decimal
) -> BudgetLimitItem:
    remaining, percent_used = calc_usage(limit.amount, spent)
    assert remaining is not None and percent_used is not None
    return BudgetLimitItem(
        id=limit.id,
        category_id=limit.category_id,
        category_name=category_name,
        month=limit.month,
        limit=limit.amount,
        spent=spent,
        remaining=remaining,
        percent_used=percent_used,
    )


def _resolve_month(month: str | None) -> tuple[str, date, datetime, datetime]:
    settings = get_settings()
    resolved = month or datetime.now(settings.default_timezone).strftime("%Y-%m")
    start, end = month_bounds(resolved, tz=settings.default_timezone)
    month_date = date.fromisoformat(f"{resolved}-01")
    return (resolved, month_date, start, end)


@router.get("", response_model=BudgetsOverview)
async def get_budgets_overview(
    session: SessionDep, user: CurrentUserDep, month: MonthQuery = None
) -> BudgetsOverview:
    resolved, month_date, start, end = _resolve_month(month)
    limits = await budget_crud.get_month_limits(session, user.id, month_date)
    spent_map = await transaction_crud.expense_by_category(session, user.id, start, end)

    overall: BudgetLimitItem | None = None
    categories: list[BudgetLimitItem] = []
    for limit, category_name in limits:
        if limit.category_id is None:
            total_spent = await transaction_crud.sum_expenses(
                session, user.id, start, end
            )
            overall = _to_item(limit, None, total_spent)
        else:
            spent = spent_map.get(limit.category_id, Decimal("0.00"))
            categories.append(_to_item(limit, category_name, spent))

    return BudgetsOverview(month=resolved, overall=overall, categories=categories)


@router.put("/overall", response_model=BudgetLimitItem)
async def update_budget_limit_item(
    data: BudgetLimitUpsert,
    session: SessionDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
) -> BudgetLimitItem:
    _, month_date, start, end = _resolve_month(month)
    limit = await budget_crud.upsert_limit(
        session, user.id, None, month_date, data.amount
    )
    total_spent = await transaction_crud.sum_expenses(session, user.id, start, end)
    return _to_item(limit, None, total_spent)


@router.put("/categories/{category_id}", response_model=BudgetLimitItem)
async def update_category_limit(
    category_id: int,
    data: BudgetLimitUpsert,
    session: SessionDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
) -> BudgetLimitItem:
    resolved, month_date, start, end = _resolve_month(month)
    category = await category_crud.get(session, user.id, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    limit = await budget_crud.upsert_limit(
        session, user.id, category_id, month_date, data.amount
    )
    spent_map = await transaction_crud.expense_by_category(session, user.id, start, end)
    return _to_item(limit, category.name, spent_map.get(category_id, Decimal("0.00")))


@router.delete("/overall", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget_limit(
    session: SessionDep, user: CurrentUserDep, month: MonthQuery = None
):
    _, month_date, _, _ = _resolve_month(month)
    deleted = await budget_crud.delete_limit(session, user.id, None, month_date)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Budget limit not found"
        )


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category_limit(
    session: SessionDep,
    user: CurrentUserDep,
    category_id: int,
    month: MonthQuery = None,
):
    _, month_date, _, _ = _resolve_month(month)
    deleted = await budget_crud.delete_limit(session, user.id, category_id, month_date)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Budget limit not found"
        )
