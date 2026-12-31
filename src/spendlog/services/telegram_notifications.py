from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from spendlog.core.uow import UnitOfWork
from spendlog.domain import budget as budget_domain
from spendlog.models import TelegramLink, User
from spendlog.repositories.analytics import AnalyticsRepository
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.recurring_payment import RecurringPaymentRepository
from spendlog.repositories.telegram import TelegramRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.telegram import BotPendingNotification
from spendlog.services.budget import BudgetService
from spendlog.services.telegram import TelegramService

NOTIFY_WINDOW_MINUTES = 60


def _in_notify_window(local_now: datetime, target_time: time) -> bool:
    scheduled = local_now.replace(
        hour=target_time.hour,
        minute=target_time.minute,
        second=0,
        microsecond=0,
    )
    diff_seconds = (local_now - scheduled).total_seconds()
    return 0 <= diff_seconds < NOTIFY_WINDOW_MINUTES * 60


def _fmt_rub(amount: Decimal) -> str:
    val = Decimal(str(amount))
    if val == val.to_integral_value():
        return f"{int(val):,}".replace(",", " ") + " ₽"
    return f"{val:,.2f}".replace(",", " ") + " ₽"


class TelegramNotificationService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.base = TelegramService(uow)
        self.telegram = TelegramRepository(uow.session)
        self.transactions = TransactionRepository(uow.session)
        self.categories = CategoryRepository(uow.session)
        self.recurring = RecurringPaymentRepository(uow.session)
        self.analytics = AnalyticsRepository(uow.session)
        self.budgets = BudgetService(uow)

    async def ack(self, chat_id: int, kind: str, period_key: str) -> None:
        user_id = await self.base.resolve_user_id(chat_id)
        await self.telegram.mark_notification_sent(
            user_id=user_id,
            kind=kind,
            period_key=period_key,
            sent_at=datetime.now(UTC),
        )

    async def get_pending(self) -> list[BotPendingNotification]:
        now_utc = datetime.now(UTC)
        rows = await self.telegram.list_all_links_with_users()
        result: list[BotPendingNotification] = []

        for link, user in rows:
            result.extend(await self._collect_for_user(link, user, now_utc))
        return result

    async def _collect_for_user(
        self, link: TelegramLink, user: User, now_utc: datetime
    ) -> list[BotPendingNotification]:
        tz = ZoneInfo(user.timezone)
        local_now = now_utc.astimezone(tz)
        local_today = local_now.date()
        day_key = local_today.isoformat()
        in_window = _in_notify_window(local_now, link.notify_time)

        items: list[BotPendingNotification] = []

        if in_window and link.empty_day_reminder_enabled:
            msg = await self._build_empty_day(user, link, local_today, day_key, tz)
            if msg:
                items.append(msg)

        if in_window and link.daily_summary_enabled:
            msg = await self._build_daily_summary(user, link, local_today, day_key, tz)
            if msg:
                items.append(msg)

        if in_window and link.weekly_summary_enabled and local_today.weekday() == 6:
            msg = await self._build_weekly_summary(user, link, local_today, now_utc)
            if msg:
                items.append(msg)

        if (
            in_window
            and local_today.day == user.period_start_day
            and (link.daily_summary_enabled or link.weekly_summary_enabled)
        ):
            msg = await self._build_period_summary(user, link, now_utc, tz)
            if msg:
                items.append(msg)

        if in_window and link.recurring_reminder_enabled:
            items.extend(await self._build_recurring_reminders(user, link, local_today))

        if link.limit_warning_enabled:
            items.extend(await self._build_limit_warnings(user, link))

        return items

    async def _build_empty_day(
        self, user: User, link: TelegramLink, local_today, day_key: str, tz: ZoneInfo
    ) -> BotPendingNotification | None:
        if await self.telegram.is_notification_sent(user.id, "empty_day", day_key):
            return None
        day_start = datetime.combine(local_today, time.min, tzinfo=tz).astimezone(UTC)
        spent = await self.transactions.sum_expenses(
            user.id, day_start, day_start + timedelta(days=1)
        )
        if spent > 0:
            return None
        return BotPendingNotification(
            chat_id=link.chat_id,
            kind="empty_day",
            period_key=day_key,
            text=(
                "📝 <b>Не забудьте записать траты за сегодня</b>\n\n"
                "За сегодняшний день пока нет ни одной операции. "
                "Если были покупки — просто напишите их в чат, например: "
                "<code>Кофе 250</code>."
            ),
        )

    async def _build_daily_summary(
        self, user: User, link: TelegramLink, local_today, day_key: str, tz: ZoneInfo
    ) -> BotPendingNotification | None:
        if await self.telegram.is_notification_sent(user.id, "daily_summary", day_key):
            return None
        day_start = datetime.combine(local_today, time.min, tzinfo=tz).astimezone(UTC)
        spent = await self.transactions.sum_expenses(
            user.id, day_start, day_start + timedelta(days=1)
        )
        overview = await self.budgets.get_overview(user, None)
        lines = [
            f"📅 <b>Итоги дня ({local_today.strftime('%d.%m')})</b>\n",
            f"Потрачено сегодня: <b>{_fmt_rub(spent)}</b>",
        ]
        if overview.overall and overview.overall.daily_budget is not None:
            daily_rub = _fmt_rub(overview.overall.daily_budget)
            lines.append(f"Можно тратить в день: <b>{daily_rub}</b>")

        return BotPendingNotification(
            chat_id=link.chat_id,
            kind="daily_summary",
            period_key=day_key,
            text="\n".join(lines),
        )

    async def _build_weekly_summary(
        self, user: User, link: TelegramLink, local_today, now_utc: datetime
    ) -> BotPendingNotification | None:
        week_key = local_today.strftime("%G-W%V")
        if await self.telegram.is_notification_sent(
            user.id, "weekly_summary", week_key
        ):
            return None
        start_dt = now_utc - timedelta(days=7)
        total = await self.transactions.sum_expenses(user.id, start_dt, now_utc)
        by_cat = await self.transactions.expense_by_category(user.id, start_dt, now_utc)
        cats_map = {c.id: c.name for c in await self.categories.list_for_user(user.id)}
        top = sorted(by_cat.items(), key=lambda x: x[1], reverse=True)[:3]
        lines = [
            "📊 <b>Итоги недели</b>\n",
            f"Всего потрачено: <b>{_fmt_rub(total)}</b>",
        ]
        if top:
            lines.append("\n<b>Топ категорий:</b>")
            for idx, (cat_id, amt) in enumerate(top, start=1):
                cat_name = cats_map.get(cat_id, "Без категории")
                lines.append(f"{idx}. {cat_name} — <b>{_fmt_rub(amt)}</b>")

        return BotPendingNotification(
            chat_id=link.chat_id,
            kind="weekly_summary",
            period_key=week_key,
            text="\n".join(lines),
        )

    async def _build_period_summary(
        self, user: User, link: TelegramLink, now_utc: datetime, tz: ZoneInfo
    ) -> BotPendingNotification | None:
        cur_start, _ = budget_domain.period_bounds(
            user.period_start_day, now=now_utc, tz=tz
        )
        prev_bounds = budget_domain.previous_period_bounds(
            "month", cur_start, period_start_day=user.period_start_day, tz=tz
        )
        if prev_bounds is None:
            return None
        prev_start, prev_end = prev_bounds
        p_start_local = prev_start.astimezone(tz).date()
        period_key = f"period:{p_start_local.isoformat()}"

        if await self.telegram.is_notification_sent(
            user.id, "period_summary", period_key
        ):
            return None

        prev_income = await self.analytics.period_income_total(
            user.id, prev_start, prev_end
        )
        prev_expense = await self.transactions.sum_expenses(
            user.id, prev_start, prev_end
        )
        by_cat = await self.transactions.expense_by_category(
            user.id, prev_start, prev_end
        )
        cats_map = {c.id: c.name for c in await self.categories.list_for_user(user.id)}
        top = sorted(by_cat.items(), key=lambda x: x[1], reverse=True)[:3]

        p_end_local = (prev_end - timedelta(days=1)).astimezone(tz).date()
        period_range = (
            f"{p_start_local.strftime('%d.%m')} — {p_end_local.strftime('%d.%m')}"
        )
        lines = [
            f"🗓 <b>Итоги периода ({period_range})</b>\n",
            f"Доходы: <b>{_fmt_rub(prev_income)}</b>",
            f"Расходы: <b>{_fmt_rub(prev_expense)}</b>",
        ]
        if top:
            lines.append("\n<b>Топ категорий расходов:</b>")
            for idx, (cat_id, amt) in enumerate(top, start=1):
                cat_name = cats_map.get(cat_id, "Без категории")
                lines.append(f"{idx}. {cat_name} — <b>{_fmt_rub(amt)}</b>")

        return BotPendingNotification(
            chat_id=link.chat_id,
            kind="period_summary",
            period_key=period_key,
            text="\n".join(lines),
        )

    async def _build_recurring_reminders(
        self, user: User, link: TelegramLink, local_today
    ) -> list[BotPendingNotification]:
        tomorrow = local_today + timedelta(days=1)
        items = await self.recurring.list_for_user(user.id)
        out: list[BotPendingNotification] = []
        for rp in items:
            if not rp.is_active or rp.next_due_date != tomorrow:
                continue
            p_key = f"rp:{rp.id}:{tomorrow.isoformat()}"
            if await self.telegram.is_notification_sent(
                user.id, "recurring_tomorrow", p_key
            ):
                continue
            out.append(
                BotPendingNotification(
                    chat_id=link.chat_id,
                    kind="recurring_tomorrow",
                    period_key=p_key,
                    text=(
                        "🔔 <b>Напоминание о регулярном платеже</b>\n\n"
                        f"Завтра ({tomorrow.strftime('%d.%m')}) списание "
                        f"<b>{rp.name}</b> на <b>{_fmt_rub(rp.amount)}</b>."
                    ),
                )
            )
        return out

    async def _build_limit_warnings(
        self, user: User, link: TelegramLink
    ) -> list[BotPendingNotification]:
        overview = await self.budgets.get_overview(user, None)
        limits = [
            *([overview.overall] if overview.overall else []),
            *overview.categories,
            *overview.flexible,
        ]
        out: list[BotPendingNotification] = []
        for item in limits:
            pct = Decimal(str(item.percent_used))
            name = item.category_name or "Общий бюджет"
            tag = item.period_start.date().isoformat()
            for threshold, kind in (
                (Decimal("100"), "limit_100"),
                (Decimal("80"), "limit_80"),
            ):
                if pct < threshold:
                    continue
                p_key = f"limit:{item.id}:{tag}:{int(threshold)}"
                if not await self.telegram.is_notification_sent(user.id, kind, p_key):
                    rem = Decimal(str(item.remaining))
                    note = (
                        f"Превышен на <b>{_fmt_rub(abs(rem))}</b>"
                        if rem < 0
                        else f"Осталось <b>{_fmt_rub(rem)}</b>"
                    )
                    out.append(
                        BotPendingNotification(
                            chat_id=link.chat_id,
                            kind=kind,
                            period_key=p_key,
                            text=(
                                f"⚠️ <b>Лимит «{name}» достиг {int(threshold)}%</b>\n\n"
                                f"Потрачено {_fmt_rub(item.spent)} ({pct:.0f}%). "
                                f"{note}."
                            ),
                        )
                    )
                break
        return out
