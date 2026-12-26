from datetime import date, datetime
from decimal import Decimal
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.core.dependencies import CurrentUserDep, SessionDep
from spendlog.core.settings import get_settings
from spendlog.crud import budget_limit as budget_crud
from spendlog.crud import transaction as transaction_crud
from spendlog.domain import budget
from spendlog.models import BudgetLimit, User
from spendlog.models.budget_limit import LimitPeriodType
from spendlog.repositories.category import CategoryRepository
from spendlog.schemas.budget import (
    BudgetLimitItem,
    BudgetLimitUpsert,
    BudgetsOverview,
    CustomBudgetLimitCreate,
)

router = APIRouter(prefix="/budgets", tags=["budgets"])

MonthQuery = Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]


async def _build_limit_item(
    session: AsyncSession,
    user: User,
    limit: BudgetLimit,
    category_name: str | None,
    spent: Decimal,
    period_start: datetime,
    period_end: datetime,
    tz: ZoneInfo,
) -> BudgetLimitItem:
    carryover = Decimal("0.00")
    if limit.rollover and limit.period_type in (
        LimitPeriodType.MONTH,
        LimitPeriodType.WEEK,
    ):
        prev_bounds = budget.previous_period_bounds(
            limit.period_type.value,
            period_start,
            period_start_day=user.period_start_day,
            tz=tz,
        )
        if prev_bounds is not None:
            prev_start, prev_end = prev_bounds
            prev_limit_amount: Decimal | None = None
            if limit.period_type == LimitPeriodType.WEEK:
                prev_limit_amount = limit.amount
            else:
                prev_month = prev_start.astimezone(tz).date().replace(day=1)
                prev_limit = await budget_crud.get_month_limit_one(
                    session, user.id, limit.category_id, prev_month
                )
                if prev_limit is not None:
                    prev_limit_amount = prev_limit.amount

            if prev_limit_amount is not None:
                if limit.category_id is None:
                    prev_spent = await transaction_crud.sum_expenses(
                        session, user.id, prev_start, prev_end
                    )
                else:
                    prev_map = await transaction_crud.expense_by_category(
                        session, user.id, prev_start, prev_end
                    )
                    prev_spent = prev_map.get(limit.category_id, Decimal("0.00"))
                carryover = budget.calculate_rollover(
                    prev_limit_amount, prev_spent, True
                )
    remaining, percent_used = budget.calc_usage(
        limit.amount, spent, carryover=carryover
    )
    assert remaining is not None and percent_used is not None
    return BudgetLimitItem(
        id=limit.id,
        category_id=limit.category_id,
        category_name=category_name,
        period_type=limit.period_type,
        start_date=limit.start_date,
        end_date=limit.end_date,
        rollover=limit.rollover,
        period_start=period_start,
        period_end=period_end,
        month=limit.month,
        limit=limit.amount,
        carryover=carryover,
        effective_limit=limit.amount + carryover,
        spent=spent,
        remaining=remaining,
        percent_used=percent_used,
    )


def _resolve_month(month: str | None) -> tuple[str, date, datetime, datetime]:
    settings = get_settings()
    resolved = month or datetime.now(settings.default_timezone).strftime("%Y-%m")
    start, end = budget.month_bounds(resolved, tz=settings.default_timezone)
    month_date = date.fromisoformat(f"{resolved}-01")
    return (resolved, month_date, start, end)


@router.get("", response_model=BudgetsOverview)
async def get_budgets_overview(
    session: SessionDep, user: CurrentUserDep, month: MonthQuery = None
) -> BudgetsOverview:
    tz = get_settings().default_timezone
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
            overall = await _build_limit_item(
                session, user, limit, None, total_spent, start, end, tz
            )
        else:
            spent = spent_map.get(limit.category_id, Decimal("0.00"))
            categories.append(
                await _build_limit_item(
                    session, user, limit, category_name, spent, start, end, tz
                )
            )

    flex_rows = await budget_crud.get_flexible_limits(session, user.id)
    flexible: list[BudgetLimitItem] = []
    for flex_limit, category_name in flex_rows:
        if flex_limit.period_type == LimitPeriodType.WEEK:
            f_start, f_end = budget.week_bounds(tz=tz)
        else:
            assert flex_limit.start_date is not None and flex_limit.end_date is not None
            f_start, f_end = budget.custom_bounds(
                flex_limit.start_date, flex_limit.end_date, tz=tz
            )
        if flex_limit.category_id is None:
            f_spent = await transaction_crud.sum_expenses(
                session, user.id, f_start, f_end
            )
        else:
            f_spent = (
                await transaction_crud.expense_by_category(
                    session, user.id, f_start, f_end
                )
            ).get(flex_limit.category_id, Decimal("0.00"))
        flexible.append(
            await _build_limit_item(
                session, user, flex_limit, category_name, f_spent, f_start, f_end, tz
            )
        )

    return BudgetsOverview(
        month=resolved, overall=overall, categories=categories, flexible=flexible
    )


@router.put("/overall", response_model=BudgetLimitItem)
async def update_budget_limit_item(
    data: BudgetLimitUpsert,
    session: SessionDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
) -> BudgetLimitItem:
    tz = get_settings().default_timezone
    _, month_date, start, end = _resolve_month(month)
    limit = await budget_crud.upsert_limit(
        session,
        user.id,
        None,
        data.amount,
        period_type=data.period_type,
        month=month_date,
        rollover=data.rollover,
    )
    if data.period_type == LimitPeriodType.WEEK:
        start, end = budget.week_bounds(tz=tz)
    total_spent = await transaction_crud.sum_expenses(session, user.id, start, end)
    return await _build_limit_item(
        session, user, limit, None, total_spent, start, end, tz=tz
    )


@router.put("/categories/{category_id}", response_model=BudgetLimitItem)
async def update_category_limit(
    category_id: int,
    data: BudgetLimitUpsert,
    session: SessionDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
) -> BudgetLimitItem:
    tz = get_settings().default_timezone
    _, month_date, start, end = _resolve_month(month)
    category = await CategoryRepository(session).get(user.id, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    limit = await budget_crud.upsert_limit(
        session,
        user.id,
        category_id,
        data.amount,
        period_type=data.period_type,
        month=month_date,
        rollover=data.rollover,
    )
    if data.period_type == LimitPeriodType.WEEK:
        start, end = budget.week_bounds(tz=tz)
    spent_map = await transaction_crud.expense_by_category(session, user.id, start, end)
    return await _build_limit_item(
        session,
        user,
        limit,
        category.name,
        spent_map.get(category_id, Decimal("0.00")),
        start,
        end,
        tz,
    )


@router.delete("/overall", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget_limit(
    session: SessionDep,
    user: CurrentUserDep,
    month: MonthQuery = None,
    period_type: LimitPeriodType = LimitPeriodType.MONTH,
):
    _, month_date, _, _ = _resolve_month(month)
    deleted = await budget_crud.delete_limit(
        session, user.id, None, month_date, period_type
    )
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
    period_type: LimitPeriodType = LimitPeriodType.MONTH,
):
    _, month_date, _, _ = _resolve_month(month)
    deleted = await budget_crud.delete_limit(
        session, user.id, category_id, month_date, period_type
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Budget limit not found"
        )


@router.post(
    "/custom", response_model=BudgetLimitItem, status_code=status.HTTP_201_CREATED
)
async def create_custom_limit(
    data: CustomBudgetLimitCreate, session: SessionDep, user: CurrentUserDep
) -> BudgetLimitItem:
    tz = get_settings().default_timezone
    category_name: str | None = None
    if data.category_id is not None:
        category = await CategoryRepository(session).get(user.id, data.category_id)
        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
            )

        category_name = category.name or None

    limit = await budget_crud.create_custom_limit(
        session, user.id, data.category_id, data.amount, data.start_date, data.end_date
    )
    c_start, c_end = budget.custom_bounds(data.start_date, data.end_date, tz=tz)
    if data.category_id is None:
        spent = await transaction_crud.sum_expenses(session, user.id, c_start, c_end)
    else:
        spent = (
            await transaction_crud.expense_by_category(session, user.id, c_start, c_end)
        ).get(data.category_id, Decimal("0.00"))

    return await _build_limit_item(
        session, user, limit, category_name, spent, c_start, c_end, tz
    )


@router.delete("/{limit_id:int}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget_limit_by_id(
    limit_id: int, session: SessionDep, user: CurrentUserDep
):
    deleted = await budget_crud.delete_limit_by_id(session, user.id, limit_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Budget limit not found"
        )
