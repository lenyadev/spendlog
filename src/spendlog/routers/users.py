from fastapi import APIRouter

from spendlog.core.dependencies import CurrentUserDep, SessionDep
from spendlog.crud import user as user_crud
from spendlog.models import User
from spendlog.schemas.user import UserSettingsRead, UserSettingsUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me/settings", response_model=UserSettingsRead)
async def read_user_settings(user: CurrentUserDep) -> User:
    return user


@router.put("/me/settings", response_model=UserSettingsRead)
async def update_user_settings(
    session: SessionDep, user: CurrentUserDep, data: UserSettingsUpdate
):
    return await user_crud.update_settings(
        session,
        user,
        needs_percent=data.needs_percent,
        wants_percent=data.wants_percent,
        future_percent=data.future_percent,
        period_start_day=data.period_start_day,
    )
