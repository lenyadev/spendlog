from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.models import User


async def get_by_email(session: AsyncSession, email: str) -> User | None:
    return await session.scalar(select(User).where(User.email == email))


async def get_by_id(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def create(session: AsyncSession, email: str, password_hash: str) -> User:
    user = User(email=email, password_hash=password_hash)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def update_settings(
    session: AsyncSession,
    user: User,
    *,
    needs_percent: int,
    wants_percent: int,
    future_percent: int,
    period_start_day: int,
) -> User:
    user.needs_percent = needs_percent
    user.wants_percent = wants_percent
    user.future_percent = future_percent
    user.period_start_day = period_start_day
    await session.commit()
    await session.refresh(user)
    return user
