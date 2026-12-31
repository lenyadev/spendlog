from datetime import datetime, time

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    String,
    Time,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from spendlog.models.base import Base, TimestampMixin


class TelegramLink(Base, TimestampMixin):
    __tablename__ = "telegram_links"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True
    )
    chat_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    username: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_weekly_summary_key: Mapped[str | None] = mapped_column(
        String(16), nullable=True
    )
    notify_time: Mapped[time] = mapped_column(
        Time, default=time(21, 0), server_default="21:00:00"
    )
    daily_summary_enabled: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="false"
    )
    weekly_summary_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default="true"
    )
    empty_day_reminder_enabled: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="false"
    )
    recurring_reminder_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default="true"
    )
    limit_warning_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default="true"
    )


class TelegramLinkCode(Base):
    __tablename__ = "telegram_link_codes"

    code: Mapped[str] = mapped_column(String(16), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class TelegramNotificationLog(Base):
    __tablename__ = "telegram_notification_logs"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "kind", "period_key", name="uq_tg_notif_user_kind_period"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    # daily_summary, weekly_summary,
    # empty_day, recurring_tomorrow,
    # limit_80, limit_100, period_summary
    kind: Mapped[str] = mapped_column(String(32))
    period_key: Mapped[str] = mapped_column(String(64))
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
