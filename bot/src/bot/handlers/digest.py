from decimal import Decimal

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.api.client import ChatNotLinkedError, SpendlogClient
from bot.texts import ERR_NOT_LINKED
from bot.utils.format import format_money

router = Router()

GROUP_LABELS = {
    "needs": "Нужды",
    "wants": "Желания",
    "future": "Накопления",
}


@router.message(Command("digest"))
async def cmd_digest(message: Message, api: SpendlogClient) -> None:
    try:
        data = await api.get_digest(message.chat.id)
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    income = Decimal(str(data.get("income_total", "0")))
    expense = Decimal(str(data.get("expense_total", "0")))
    balance = Decimal(str(data.get("balance", "0")))
    sign = "+" if balance > 0 else ""

    lines = [
        "📌 <b>Сводка за период</b>\n",
        f"📥 Доходы: <b>{format_money(income)}</b>",
        f"📤 Расходы: <b>{format_money(expense)}</b>",
        f"💰 Баланс: <b>{sign}{format_money(balance)}</b>\n",
    ]

    daily = data.get("daily_budget")
    days = data.get("remaining_days")
    if daily is not None and days is not None:
        lines.append(
            f"💸 <b>Можно тратить в день:</b> {format_money(daily)} "
            f"(осталось {days} дн.)\n"
        )
    elif data.get("overall_remaining") is not None:
        lines.append(
            f"⚠️ <b>Общий лимит исчерпан</b> "
            f"(остаток: {format_money(data['overall_remaining'])})\n"
        )

    groups = data.get("allocation", {}).get("groups", [])
    if groups:
        lines.append("⚖️ <b>Распределение дохода:</b>")
        for g in groups:
            name = GROUP_LABELS.get(g["group"], g["group"])
            share = f"{float(g['share']):.0f}%" if g.get("share") is not None else "0%"
            target = f"{float(g['target_share']):.0f}%"
            lines.append(f"• {name}: <b>{share}</b> (цель {target})")
        lines.append("")

    insights = data.get("insights", [])
    lines.append("💡 <b>Инсайты:</b>")
    if insights:
        for ins in insights:
            icon = "⚠️" if ins["severity"] == "warning" else "•"
            lines.append(f"{icon} <b>{ins['title']}:</b> {ins['message']}")
    else:
        lines.append("• Всё в норме, отклонений не выявлено.")

    await message.answer("\n".join(lines))
