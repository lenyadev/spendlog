from datetime import datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Query

from spendlog.core.dependencies import CurrentUserDep, SessionDep
from spendlog.core.settings import get_settings
from spendlog.crud import report as report_crud
from spendlog.domain.budget import build_allocation_report, month_bounds
from spendlog.models.category import CategoryGroup
from spendlog.schemas.report import (
    AllocationReportResponse,
    CategoryReport,
    CategoryTotal,
    ReportFilters,
)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/categories", response_model=CategoryReport)
async def get_categories_report(
    session: SessionDep,
    user: CurrentUserDep,
    filters: Annotated[ReportFilters, Query()],
) -> CategoryReport:
    rows = await report_crud.totals_by_category(session, user.id, filters)
    items = [
        CategoryTotal(
            category_id=row.id,
            category_name=row.name,
            group=row.group,
            total=row.total,
        )
        for row in rows
    ]
    total = sum((item.total for item in items), Decimal("0.00"))
    return CategoryReport(items=items, total=total)


@router.get("/allocation", response_model=AllocationReportResponse)
async def get_allocation_report(
    session: SessionDep,
    user: CurrentUserDep,
    month: str | None = Query(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
) -> AllocationReportResponse:
    settings = get_settings()
    resolved_month = month or datetime.now(settings.default_timezone).strftime("%Y-%m")
    start, end = month_bounds(resolved_month, tz=settings.default_timezone)
    rows = await report_crud.totals_by_group(session, user.id, start, end)
    targets = {
        CategoryGroup.NEEDS: user.needs_percent,
        CategoryGroup.WANTS: user.wants_percent,
        CategoryGroup.FUTURE: user.future_percent,
    }
    return build_allocation_report(resolved_month, rows, targets)
