from datetime import date
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Numeric,
    text,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.orm import Mapped, mapped_column

from spendlog.models.base import Base, TimestampMixin


class LimitPeriodType(StrEnum):
    MONTH = "month"
    WEEK = "week"
    CUSTOM = "custom"


class BudgetLimit(Base, TimestampMixin):
    __tablename__ = "budget_limits"
    __table_args__ = (
        CheckConstraint("amount > 0", "amount_positive"),
        Index(
            "uq_budget_limits_month",
            "user_id",
            "category_id",
            "month",
            unique=True,
            postgresql_nulls_not_distinct=True,
            postgresql_where=text("period_type = 'month'"),
        ),
        Index(
            "uq_budget_limits_week",
            "user_id",
            "category_id",
            unique=True,
            postgresql_nulls_not_distinct=True,
            postgresql_where=text("period_type = 'week'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"), nullable=True
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    period_type: Mapped[LimitPeriodType] = mapped_column(
        SQLEnum(
            LimitPeriodType,
            name="periodtype",
            values_callable=lambda obj: [e.value for e in obj],
            native_enum=False,
            length=16,
        ),
        server_default="month",
    )
    month: Mapped[date | None] = mapped_column(Date(), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date(), nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date(), nullable=True)
    rollover: Mapped[bool] = mapped_column(Boolean(), server_default=text("false"))
