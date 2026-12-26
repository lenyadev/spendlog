from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy.exc import IntegrityError

from spendlog.core import security
from spendlog.core.settings import Settings, get_settings
from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import (
    ConflictError,
    ForbiddenError,
    UnauthorizedError,
)
from spendlog.models import User
from spendlog.repositories.refresh_token import RefreshTokenRepository
from spendlog.repositories.user import UserRepository
from spendlog.schemas.auth import UserCreate


@dataclass(frozen=True)
class AuthResult:
    access_token: str
    refresh_token: str


@dataclass(frozen=True)
class _RefreshTokenData:
    raw_token: str
    token_hash: str
    expires_at: datetime


class AuthService:
    def __init__(self, uow: UnitOfWork, settings: Settings) -> None:
        self.uow = uow
        self.settings = settings
        self.users = UserRepository(uow.session)
        self.tokens = RefreshTokenRepository(uow.session)

    def _build_refresh_token_data(self) -> _RefreshTokenData:
        settings = get_settings()
        raw_token, token_hash = security.create_refresh_token()
        expires_at = datetime.now(tz=UTC) + settings.refresh_token_ttl
        return _RefreshTokenData(raw_token, token_hash, expires_at)

    async def _add_refresh_token(self, user_id: int, family_id: UUID) -> str:
        token_data = self._build_refresh_token_data()
        await self.tokens.create(
            user_id=user_id,
            expires_at=token_data.expires_at,
            family_id=family_id,
            token_hash=token_data.token_hash,
        )
        return token_data.raw_token

    async def register(self, data: UserCreate) -> User:
        if not self.settings.allow_registration:
            raise ForbiddenError("Registration is disabled")

        if await self.users.get_by_email(data.email) is not None:
            raise ConflictError("Email already registered")

        hashed = await security.hash_password_async(data.password)
        user = User(email=data.email, password_hash=hashed)
        self.users.add(user)
        try:
            await self.uow.flush()
        except IntegrityError:
            raise ConflictError("Email already registered") from None
        return user

    async def login(self, email: str, password: str) -> AuthResult:
        user = await self.users.get_by_email(email)
        hashed = user.password_hash if user else security.DUMMY_HASH
        password_ok = await security.verify_password_async(password, hashed)

        if user is None or not password_ok:
            raise UnauthorizedError("Incorrect email or password")

        raw_token = await self._add_refresh_token(user.id, uuid4())
        await self.uow.flush()
        return AuthResult(
            access_token=security.create_access_token(user.id),
            refresh_token=raw_token,
        )

    async def refresh(self, raw_token: str) -> AuthResult:
        old_token = await self.tokens.get_by_hash(
            security.hash_refresh_token(raw_token)
        )
        if old_token is None:
            raise UnauthorizedError("Refresh token is invalid")

        if old_token.used_at is not None:
            # Reuse detected: revoke entire family and commit.
            # Must persist despite the request failing with 401.
            await self.tokens.revoke_family(old_token.family_id)
            await self.uow.flush()
            await self.uow.commit()
            raise UnauthorizedError("Refresh token is invalid")

        if not RefreshTokenRepository.is_valid(old_token):
            raise UnauthorizedError("Refresh token is invalid")

        token_data = self._build_refresh_token_data()
        await self.tokens.rotate(
            old_token, token_data.expires_at, token_data.token_hash
        )
        return AuthResult(
            access_token=security.create_access_token(old_token.user_id),
            refresh_token=token_data.raw_token,
        )

    async def logout(self, raw_token: str) -> None:
        token = await self.tokens.get_by_hash(security.hash_refresh_token(raw_token))
        if token is None:
            return
        await self.tokens.revoke_family(token.family_id)
        await self.uow.flush()
