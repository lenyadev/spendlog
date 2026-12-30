import pytest

from spendlog.domain.exceptions import NotFoundError
from spendlog.schemas.user import UserSettingsUpdate
from spendlog.services.user import UserService


async def test_get_user(user_service: UserService, user):
    found = await user_service.get(user.id)
    assert found.id == user.id


async def test_get_user_nonexistent_raises(user_service: UserService):
    with pytest.raises(NotFoundError, match="User not found"):
        await user_service.get(999999)


async def test_update_user_settings(user_service: UserService, user):
    data = UserSettingsUpdate(
        needs_percent=60,
        wants_percent=25,
        future_percent=15,
        period_start_day=10,
    )
    updated = await user_service.update_settings(user, data)
    assert updated.needs_percent == 60
    assert updated.period_start_day == 10
