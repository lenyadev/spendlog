from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from spendlog.domain.enums import RecurringFrequency, TransactionType
from spendlog.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from spendlog.models.category import Category
    from spendlog.models.tag import Tag


class RecurringPayment(Base, TimestampMixin):
    __tablename__ = "recurring_payments"
    __table_args__ = (
        CheckConstraint("amount > 0", name="amount_positive"),
        CheckConstraint(
            "day_of_month IS NULL OR (day_of_month BETWEEN 1 AND 31)",
            name="day_of_month_valid",
        ),
        Index("ix_recurring_payments_user_id", "user_id"),
        Index("ix_recurring_payments_due", "is_active", "next_due_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT")
    )
    type: Mapped[TransactionType] = mapped_column(
        SQLEnum(
            TransactionType,
            name="transactiontype",
            native_enum=True,
            create_type=False,
            values_callable=lambda obj: [e.value for e in obj],
        )
    )
    comment: Mapped[str | None] = mapped_column(String(255))
    frequency: Mapped[RecurringFrequency] = mapped_column(
        SQLEnum(
            RecurringFrequency,
            name="recurringfrequency",
            native_enum=True,
            values_callable=lambda obj: [e.value for e in obj],
        )
    )
    next_due_date: Mapped[date] = mapped_column(Date)
    day_of_month: Mapped[int | None] = mapped_column()
    is_active: Mapped[bool] = mapped_column(default=True)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    tags: Mapped[list["Tag"]] = relationship(
        secondary="recurring_payment_tags", back_populates="recurring_payments"
    )
    category: Mapped["Category"] = relationship()


class RecurringPaymentTag(Base):
    __tablename__ = "recurring_payment_tags"
    __table_args__ = (
        Index(
            "ix_recurring_payment_tags_tag_id_rp_id",
            "tag_id",
            "recurring_payment_id",
        ),
    )

    recurring_payment_id: Mapped[int] = mapped_column(
        ForeignKey("recurring_payments.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(
        ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True
    )
