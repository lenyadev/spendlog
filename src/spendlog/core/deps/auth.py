from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from spendlog.core.deps.session import SessionDep, SettingsDep
from spendlog.core.deps.uow import UowDep
from spendlog.core.security import decode_access_token
from spendlog.domain.exceptions import UnauthorizedError
from spendlog.models import User
from spendlog.repositories.user import UserRepository
from spendlog.services.auth import AuthService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: SessionDep,
) -> User:
    user_id = decode_access_token(token)
    if user_id is None:
        raise UnauthorizedError("Could not validate credentials")

    user = await UserRepository(session).get_by_id(user_id)
    if user is None:
        raise UnauthorizedError("Could not validate credentials")

    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def get_auth_service(uow: UowDep, settings: SettingsDep) -> AuthService:
    return AuthService(uow, settings)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
