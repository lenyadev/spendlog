from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.report_exporter import ReportExportService


def get_report_export_service(uow: UowDep) -> ReportExportService:
    return ReportExportService(uow)


ReportExportServiceDep = Annotated[
    ReportExportService, Depends(get_report_export_service)
]
