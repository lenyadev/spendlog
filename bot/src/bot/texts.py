from datetime import date
from decimal import Decimal
from typing import Any

from bot.utils.format import format_money, format_month_ru, format_period_ru

# --- Справка и приветствие ---

HELP_TEXT = (
    "<b>Spendlog Bot</b>\n\n"
    "<b>Запись операций:</b>\n"
    "• <code>Кофе 250</code> или <code>250 обед #работа</code> — расход\n"
    "• <code>вчера такси 450</code> или "
    "<code>28.12 кофе 250</code> — операция за дату\n"
    "• <code>+50000 Зарплата #аванс</code> — доход\n"
    "• Ответ (reply) числом на сообщение бота — исправить сумму\n\n"
    "<b>Команды:</b>\n"
    "• /digest — сводка, баланс, дневной лимит и инсайты\n"
    "• /stats — график расходов за неделю или месяц\n"
    "• /budget — остаток лимитов и дневной бюджет\n"
    "• /last — последние 5 операций с удалением\n"
    "• /find <code>текст</code> — поиск операций и сумма за месяц\n"
    "• /export — выгрузка отчёта в Excel или PDF\n"
    "• /goals — цели накоплений и пополнение\n"
    "• /templates — быстрые шаблоны в один тап\n"
    "• /undo — отменить последнюю операцию\n"
    "• /cancel — отменить текущее действие\n"
    "• /link <code>КОД</code> — привязать аккаунт\n"
    "• /unlink — отвязать чат\n"
    "• /help — эта справка"
)


WELCOME_TEXT = (
    "Добро пожаловать! Чтобы начать, привяжите аккаунт командой /link <code>КОД</code> \
    (код можно получить в настройках Spendlog).\n\n"
    + HELP_TEXT
)

# --- Ошибки и статусы ---

ERR_NOT_LINKED = (
    "Чат не привязан. Получите код в настройках Spendlog "
    "и отправьте /link <code>КОД</code>."
)
ERR_INVALID_CODE = "Код неверный или истёк. Сгенерируйте новый в настройках Spendlog."
ERR_NO_CATEGORIES = "У вас нет ни одной категории. Создайте их в веб-версии."
ERR_NOTHING_TO_UNDO = "Нет операций из бота для отмены."
ERR_SESSION_EXPIRED = "Сессия выбора устарела. Отправьте операцию заново."
ERR_GOAL_SESSION_EXPIRED = "Сессия устарела. Вызовите /goals заново."
ERR_SERVER_UNAVAILABLE = "Сервер временно недоступен. Попробуйте через пару секунд."
ERR_INTERNAL = "Произошла внутренняя ошибка. Попробуйте ещё раз."

ERR_PARSE_EMPTY = "Пустое сообщение."
ERR_PARSE_NO_AMOUNT = (
    "Не нашёл сумму. Примеры:\n"
    "• <code>Кофе 250 #утро</code> (расход)\n"
    "• <code>+50000 Зарплата</code> (доход)"
)
ERR_PARSE_INVALID_AMOUNT = "Некорректная сумма."
ERR_PARSE_NON_POSITIVE = "Сумма должна быть больше нуля."
ERR_INVALID_GOAL_AMOUNT = "Введите корректное число, например: <code>5000</code>"

MSG_LINK_USAGE = "Укажите код: <code>/link ABC123</code>"
MSG_LINKED = (
    "Чат привязан! Теперь можно записывать траты, например: <code>Кофе 250</code>"
)
MSG_UNLINKED = "Чат отвязан от аккаунта Spendlog."
MSG_ALREADY_UNLINKED = "Этот чат и так не привязан."
MSG_CANCELLED = "Отменено."
MSG_ACTION_CANCELLED = "Действие отменено."
MSG_GOAL_AMOUNT_PROMPT = (
    "Введите сумму пополнения (например, <code>5000</code>) или /cancel для отмены:"
)
MSG_NO_BUDGETS = "Лимиты бюджета не заданы. Настройте их в разделе «Бюджет»."
MSG_NO_GOALS = "У вас пока нет целей. Создайте их в веб-версии."


# --- Динамические шаблоны ---


def tx_saved(
    amount: str | Decimal,
    tx_type: str,
    category_name: str,
    comment: str | None,
    tags: list[str] | None = None,
) -> str:
    prefix = "Доход" if tx_type == "income" else "Расход"
    desc = f" ({comment})" if comment else ""
    tags_str = f" {' '.join(f'#{t}' for t in tags)}" if tags else ""
    return f"{prefix}: <b>{format_money(amount)}</b> — {category_name}{desc}{tags_str}"


def choose_category_prompt(amount: str | Decimal, tx_type: str) -> str:
    label = "Доход" if tx_type == "income" else "Расход"
    return f"{label}: <b>{format_money(amount)}</b>. Выберите категорию:"


def tx_undone(amount: str | Decimal, comment: str | None) -> str:
    desc = f" ({comment})" if comment else ""
    return f"Отменено: <b>{format_money(amount)}</b>{desc}"


def goal_contributed(amount: str | Decimal) -> str:
    return f"✅ Цель пополнена на <b>{format_money(amount)}</b>!"


def stats_title(date_from: date, date_to: date) -> str:
    return f"Расходы ({format_period_ru(date_from, date_to)})"


def stats_caption(title: str, total: str | Decimal) -> str:
    return f"📊 <b>{title}</b> — всего <b>{format_money(total)}</b>"


def stats_empty(days: int) -> str:
    return f"За последние {days} дн. расходов нет."


def _progress_bar(percent_raw: str | Decimal) -> str:
    pct = float(Decimal(str(percent_raw)))
    filled = max(0, min(10, round(pct / 10)))
    return f"[{'█' * filled}{'░' * (10 - filled)}] {pct:.0f}%"


def _format_daily_allowance(item: dict[str, Any]) -> str | None:
    daily_raw = item.get("daily_budget")
    days = item.get("remaining_days")
    if daily_raw is None or days is None:
        return None

    daily = Decimal(str(daily_raw))
    if daily <= 0:
        return (
            f"  └ Можно тратить в день: <b>{format_money(0)}</b> (осталось {days} дн.)"
        )
    return (
        f"  └ Можно тратить в день: <b>{format_money(daily)}</b> (осталось {days} дн.)"
    )


def _format_limit_line(name: str, item: dict[str, Any]) -> str:
    spent = format_money(item["spent"])
    eff_limit = format_money(item["effective_limit"])
    remaining = Decimal(str(item["remaining"]))
    bar = _progress_bar(item["percent_used"])
    if remaining < 0:
        status = f"⚠️ перерасход <b>{format_money(abs(remaining))}</b>"
    else:
        status = f"осталось <b>{format_money(remaining)}</b>"
    return f"• <b>{name}</b>: {spent} / {eff_limit} ({status})\n  <code>{bar}</code>"


def budget_overview(overview: dict[str, Any]) -> str:
    month_label = format_month_ru(overview["month"])
    lines = [f"💰 <b>Бюджет за {month_label}</b>\n"]

    overall = overview.get("overall")
    categories = overview.get("categories", [])
    flexible = overview.get("flexible", [])

    if overall:
        lines.append(_format_limit_line("Общий лимит", overall))
        daily_line = _format_daily_allowance(overall)
        if daily_line:
            lines.append(daily_line)
        lines.append("")

    if categories:
        lines.append("<b>По категориям:</b>")
        for cat in categories:
            lines.append(
                _format_limit_line(cat.get("category_name") or "Категория", cat)
            )

    if flexible:
        lines.append("\n<b>Гибкие лимиты:</b>")
        for fl in flexible:
            lines.append(_format_limit_line(fl.get("category_name") or "Лимит", fl))

    return "\n".join(lines)


def goals_list(goals: list[dict[str, Any]]) -> str:
    lines = ["🎯 <b>Цели накоплений</b>\n"]
    for g in goals:
        done = "✅ " if g.get("status") == "achieved" else "• "
        pct = float(Decimal(str(g["progress_percent"])))
        cur = format_money(g["current_amount"])
        target = format_money(g["target_amount"])
        lines.append(f"{done}<b>{g['name']}</b>: {cur} / {target} ({pct:.0f}%)")
    return "\n".join(lines)


def weekly_summary(item: dict[str, Any]) -> str:
    total = format_money(item["total_spent"])
    top = item.get("top_categories", [])
    if not top:
        return (
            "📊 <b>Итоги недели</b>\n\n"
            f"Всего потрачено: <b>{total}</b>\n"
            "За последние 7 дней расходов не было."
        )

    lines = [
        "📊 <b>Итоги недели</b>\n",
        f"Всего потрачено: <b>{total}</b>\n",
        "<b>Топ категорий:</b>",
    ]
    for idx, cat in enumerate(top, start=1):
        lines.append(
            f"{idx}. {cat['category_name']} — <b>{format_money(cat['amount'])}</b>"
        )
    return "\n".join(lines)
