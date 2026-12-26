from fastapi import APIRouter

from spendlog.core.dependencies import CurrentUserDep, UserServiceDep
from spendlog.models import User
from spendlog.schemas.user import UserSettingsRead, UserSettingsUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me/settings", response_model=UserSettingsRead)
async def read_user_settings(user: CurrentUserDep) -> User:
    return user


@router.put("/me/settings", response_model=UserSettingsRead)
async def update_user_settings(
    user: CurrentUserDep,
    data: UserSettingsUpdate,
    service: UserServiceDep,
) -> User:
    return await service.update_settings(user, data)
