from fastapi import APIRouter

from spendlog.core.dependencies import AnalyticsServiceDep, CurrentUserDep
from spendlog.schemas.analytics import AnalyticsComparisonResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/comparison", response_model=AnalyticsComparisonResponse)
async def get_comparison_analytics(
    service: AnalyticsServiceDep, user: CurrentUserDep
) -> AnalyticsComparisonResponse:
    return await service.get_comparison(user)
