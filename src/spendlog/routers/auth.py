from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from spendlog.core.dependencies import (
    AuthServiceDep,
    CurrentUserDep,
    SettingsDep,
)
from spendlog.core.settings import get_settings
from spendlog.domain.exceptions import UnauthorizedError
from spendlog.models import User
from spendlog.schemas.auth import (
    RegistrationStatus,
    Token,
    UserCreate,
    UserRead,
)

router = APIRouter(prefix="/auth", tags=["auth"])
REFRESH_COOKIE_KEY = "refresh_token"
REFRESH_COOKIE_PATH = "/auth"


def _set_refresh_cookie(response: Response, raw_token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=REFRESH_COOKIE_KEY,
        value=raw_token,
        max_age=settings.cookie_max_age,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        samesite=settings.cookie_samesite,
        secure=settings.cookie_secure,
    )


def _delete_refresh_cookie(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(
        REFRESH_COOKIE_KEY,
        path=REFRESH_COOKIE_PATH,
        samesite=settings.cookie_samesite,
        secure=settings.cookie_secure,
    )


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserRead)
async def register(data: UserCreate, service: AuthServiceDep) -> User:
    return await service.register(data)


@router.post("/login", response_model=Token)
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: AuthServiceDep,
    response: Response,
) -> Token:
    result = await service.login(form.username, form.password)
    _set_refresh_cookie(response, result.refresh_token)
    return Token(access_token=result.access_token)


@router.get("/me", response_model=UserRead)
async def me(user: CurrentUserDep) -> User:
    return user


@router.post("/refresh", response_model=Token)
async def refresh(
    service: AuthServiceDep,
    response: Response,
    raw_token: Annotated[str | None, Cookie(alias=REFRESH_COOKIE_KEY)] = None,
) -> Token:
    if raw_token is None:
        raise UnauthorizedError("Refresh token is invalid")

    result = await service.refresh(raw_token)
    _set_refresh_cookie(response, result.refresh_token)
    return Token(access_token=result.access_token)


@router.post("/logout", response_class=Response, status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    service: AuthServiceDep,
    response: Response,
    raw_token: Annotated[str | None, Cookie(alias=REFRESH_COOKIE_KEY)] = None,
) -> None:
    if raw_token is None:
        return

    await service.logout(raw_token)
    _delete_refresh_cookie(response)


@router.get("/registration-status", response_model=RegistrationStatus)
async def registration_status(settings: SettingsDep) -> RegistrationStatus:
    return RegistrationStatus(enabled=settings.allow_registration)
