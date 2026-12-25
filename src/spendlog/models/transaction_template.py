from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Index, Numeric, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from spendlog.models.base import Base
from spendlog.models.transaction import TransactionType

if TYPE_CHECKING:
    from spendlog.models.category import Category
    from spendlog.models.tag import Tag


class TransactionTemplate(Base):
    __tablename__ = "transaction_templates"
    __table_args__ = (
        Index(
            "uq_transaction_templates_user_id_lower_name",
            "user_id",
            text("lower(name)"),
            unique=True,
        ),
        Index("ix_transaction_templates_user_id", "user_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT")
    )
    type: Mapped[TransactionType] = mapped_column(
        SQLEnum(
            TransactionType,
            name="transactiontype",
            native_enum=True,
            values_callable=lambda obj: [e.value for e in obj],
        )
    )
    comment: Mapped[str | None] = mapped_column(String(255))
    tags: Mapped[list["Tag"]] = relationship(
        secondary="template_tags", back_populates="templates"
    )
    category: Mapped["Category"] = relationship()


class TemplateTag(Base):
    __tablename__ = "template_tags"
    __table_args__ = (
        Index("ix_template_tags_tag_id_template_id", "tag_id", "template_id"),
    )

    template_id: Mapped[int] = mapped_column(
        ForeignKey("transaction_templates.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(
        ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True
    )
