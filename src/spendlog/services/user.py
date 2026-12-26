from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import NotFoundError
from spendlog.models import User
from spendlog.repositories.user import UserRepository
from spendlog.schemas.user import UserSettingsUpdate


class UserService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.users = UserRepository(uow.session)

    async def get(self, user_id: int) -> User:
        user = await self.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    async def update_settings(self, user: User, data: UserSettingsUpdate) -> User:
        user.needs_percent = data.needs_percent
        user.wants_percent = data.wants_percent
        user.future_percent = data.future_percent
        user.period_start_day = data.period_start_day
        await self.uow.flush()
        return user
