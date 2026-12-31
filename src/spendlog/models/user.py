from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from spendlog.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from spendlog.models.category import Category
    from spendlog.models.transaction import Transaction


class User(Base, TimestampMixin):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint(
            "period_start_day BETWEEN 1 AND 28", name="ck_users_period_start_day"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(100))
    password_hash: Mapped[str] = mapped_column(String(255))
    categories: Mapped[list[Category]] = relationship(back_populates="user")
    transactions: Mapped[list[Transaction]] = relationship(back_populates="user")
    needs_percent: Mapped[int] = mapped_column(Integer, default=50, server_default="50")
    wants_percent: Mapped[int] = mapped_column(Integer, default=30, server_default="30")
    future_percent: Mapped[int] = mapped_column(
        Integer, default=20, server_default="20"
    )
    period_start_day: Mapped[int] = mapped_column(
        Integer, default=1, server_default="1"
    )
    timezone: Mapped[str] = mapped_column(
        String(64), default="Europe/Moscow", server_default="Europe/Moscow"
    )
