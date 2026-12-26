from typing import Annotated

from fastapi import APIRouter, Query

from spendlog.core.dependencies import AnalyticsServiceDep, CurrentUserDep
from spendlog.schemas.report import (
    AllocationReportResponse,
    CategoryReport,
    ReportFilters,
)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/categories", response_model=CategoryReport)
async def get_categories_report(
    service: AnalyticsServiceDep,
    user: CurrentUserDep,
    filters: Annotated[ReportFilters, Query()],
) -> CategoryReport:
    return await service.get_categories_report(user, filters)


@router.get("/allocation", response_model=AllocationReportResponse)
async def get_allocation_report(
    service: AnalyticsServiceDep,
    user: CurrentUserDep,
    month: str | None = Query(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
) -> AllocationReportResponse:
    return await service.get_allocation_report(user, month)
