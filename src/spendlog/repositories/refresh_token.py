from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_hash(self, token_hash: str) -> RefreshToken | None:
        stmt = (
            select(RefreshToken)
            .where(RefreshToken.token_hash == token_hash)
            .with_for_update()
        )
        return await self.session.scalar(stmt)

    def add(self, refresh_token: RefreshToken) -> None:
        self.session.add(refresh_token)

    async def revoke_family(self, family_id: UUID) -> None:
        stmt = (
            update(RefreshToken)
            .where(
                RefreshToken.family_id == family_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values({"revoked_at": datetime.now(tz=UTC)})
        )
        await self.session.execute(stmt)

    @staticmethod
    def is_valid(refresh_token: RefreshToken) -> bool:
        now = datetime.now(tz=UTC)
        return (
            (refresh_token.used_at is None)
            and (refresh_token.revoked_at is None)
            and (refresh_token.expires_at > now)
        )

    async def create(
        self,
        user_id: int,
        expires_at: datetime,
        family_id: UUID,
        token_hash: str,
    ) -> RefreshToken:
        token = RefreshToken(
            user_id=user_id,
            expires_at=expires_at,
            family_id=family_id,
            token_hash=token_hash,
        )
        self.session.add(token)
        await self.session.flush()
        return token

    async def rotate(
        self,
        refresh_token: RefreshToken,
        new_expires_at: datetime,
        new_token_hash: str,
    ) -> RefreshToken:
        refresh_token.used_at = datetime.now(tz=UTC)
        await self.session.flush()
        return await self.create(
            refresh_token.user_id,
            new_expires_at,
            refresh_token.family_id,
            new_token_hash,
        )
