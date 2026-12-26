from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from spendlog.models.base import Base

if TYPE_CHECKING:
    from spendlog.models.recurring_payment import RecurringPayment
    from spendlog.models.transaction import Transaction
    from spendlog.models.transaction_template import TransactionTemplate


class Tag(Base):
    __tablename__ = "tags"
    __table_args__ = (
        Index(
            "uq_tags_user_id_lower_name", "user_id", text("lower(name)"), unique=True
        ),
        Index("ix_tags_user_id", "user_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(32))
    transactions: Mapped[list["Transaction"]] = relationship(
        secondary="transaction_tags", back_populates="tags"
    )
    templates: Mapped[list["TransactionTemplate"]] = relationship(
        secondary="template_tags", back_populates="tags"
    )
    recurring_payments: Mapped[list["RecurringPayment"]] = relationship(
        secondary="recurring_payment_tags", back_populates="tags"
    )


class TransactionTag(Base):
    __tablename__ = "transaction_tags"
    __table_args__ = (
        Index("ix_transaction_tags_tag_id_transaction_id", "tag_id", "transaction_id"),
    )

    transaction_id: Mapped[int] = mapped_column(
        ForeignKey("transactions.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(
        ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True
    )
