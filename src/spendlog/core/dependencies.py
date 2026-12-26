from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.crud import user as user_crud
from spendlog.db import get_session
from spendlog.models import User
from spendlog.security import decode_access_token
from spendlog.settings import Settings, get_settings

SessionDep = Annotated[AsyncSession, Depends(get_session)]
SettingsDep = Annotated[Settings, Depends(get_settings)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep
) -> User:
    user_id = decode_access_token(token)
    if user_id is None:
        raise unauthorized()

    user = await user_crud.get_by_id(session=session, user_id=user_id)
    if user is None:
        raise unauthorized()

    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]
