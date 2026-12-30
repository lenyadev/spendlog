from typing import Annotated

from fastapi import APIRouter, Query, Response

from spendlog.core.deps import (
    AnalyticsServiceDep,
    CurrentUserDep,
    ReportExportServiceDep,
)
from spendlog.schemas.report import (
    AllocationReportResponse,
    CategoryReport,
    ReportFilters,
)
from spendlog.services.report_exporter import ExportFormat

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


@router.get("/export")
async def export_report(
    service: ReportExportServiceDep,
    user: CurrentUserDep,
    filters: Annotated[ReportFilters, Query()],
    format: ExportFormat = Query(default="xlsx"),
) -> Response:
    artifact = await service.export(user, filters, format)
    return Response(
        content=artifact.content,
        media_type=artifact.media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{artifact.filename}"',
        },
    )
