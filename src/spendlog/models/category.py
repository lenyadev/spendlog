from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from spendlog.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from spendlog.models.transaction import Transaction
    from spendlog.models.user import User


class CategoryGroup(StrEnum):
    NEEDS = "needs"
    WANTS = "wants"
    FUTURE = "future"


class CategoryIcon(StrEnum):
    FOOD = "food"
    TRANSPORT = "transport"
    HOUSING = "housing"
    HEALTH = "health"
    SHOPPING = "shopping"
    ENTERTAINMENT = "entertainment"
    TELECOM = "telecom"
    EDUCATION = "education"
    CLOTHES = "clothes"
    GIFTS = "gifts"
    SPORT = "sport"
    TRAVEL = "travel"
    PETS = "pets"
    SALARY = "salary"
    SAVINGS = "savings"
    OTHER = "other"


class Category(Base, TimestampMixin):
    __tablename__ = "categories"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_categories_user_id_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    user: Mapped[User] = relationship(back_populates="categories")
    transactions: Mapped[list[Transaction]] = relationship(back_populates="category")
    group: Mapped[CategoryGroup | None] = mapped_column(
        SQLEnum(
            CategoryGroup,
            name="categorygroup",
            native_enum=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=True,
    )
    icon: Mapped[str | None] = mapped_column(String(32), default=None)
