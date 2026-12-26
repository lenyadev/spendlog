import pytest

from spendlog.core import security
from spendlog.domain.exceptions import (
    ConflictError,
    UnauthorizedError,
)
from spendlog.models import User
from spendlog.repositories.user import UserRepository
from spendlog.schemas.auth import UserCreate
from spendlog.services.auth import AuthService


async def test_register(auth_service: AuthService, settings):
    user = await auth_service.register(
        UserCreate(email="new@test.com", password="password123")
    )
    assert user.email == "new@test.com"


async def test_register_duplicate_raises(auth_service: AuthService, settings, user):
    with pytest.raises(ConflictError, match="already registered"):
        await auth_service.register(
            UserCreate(email=user.email, password="password123")
        )


async def test_login(auth_service: AuthService, session):
    hashed = await security.hash_password_async("password123")
    user = User(email="login@test.com", password_hash=hashed)
    UserRepository(session).add(user)
    await session.flush()

    result = await auth_service.login("login@test.com", "password123")
    assert result.access_token
    assert result.refresh_token


async def test_login_wrong_password_raises(auth_service: AuthService, session):
    hashed = await security.hash_password_async("password123")
    user = User(email="wrongpw@test.com", password_hash=hashed)
    UserRepository(session).add(user)
    await session.flush()

    with pytest.raises(UnauthorizedError, match="Incorrect email or password"):
        await auth_service.login("wrongpw@test.com", "wrongpassword")


async def test_login_unknown_email_raises(auth_service: AuthService):
    with pytest.raises(UnauthorizedError):
        await auth_service.login("nobody@test.com", "password123")


async def test_refresh_rotates_token(auth_service: AuthService, session):
    hashed = await security.hash_password_async("password123")
    user = User(email="refresh@test.com", password_hash=hashed)
    UserRepository(session).add(user)
    await session.flush()

    login = await auth_service.login("refresh@test.com", "password123")
    result = await auth_service.refresh(login.refresh_token)
    assert result.refresh_token != login.refresh_token


async def test_refresh_reuse_revokes_family(auth_service: AuthService, session):
    hashed = await security.hash_password_async("password123")
    user = User(email="reuse@test.com", password_hash=hashed)
    UserRepository(session).add(user)
    await session.flush()

    login = await auth_service.login("reuse@test.com", "password123")
    await auth_service.refresh(login.refresh_token)  # old used
    with pytest.raises(UnauthorizedError):
        await auth_service.refresh(login.refresh_token)  # reuse


async def test_logout_revokes_family(auth_service: AuthService, session):
    hashed = await security.hash_password_async("password123")
    user = User(email="logout@test.com", password_hash=hashed)
    UserRepository(session).add(user)
    await session.flush()

    login = await auth_service.login("logout@test.com", "password123")
    await auth_service.logout(login.refresh_token)
    with pytest.raises(UnauthorizedError):
        await auth_service.refresh(login.refresh_token)
