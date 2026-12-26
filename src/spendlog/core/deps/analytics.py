from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.analytics import AnalyticsService


def get_analytics_service(uow: UowDep) -> AnalyticsService:
    return AnalyticsService(uow)


AnalyticsServiceDep = Annotated[AnalyticsService, Depends(get_analytics_service)]
