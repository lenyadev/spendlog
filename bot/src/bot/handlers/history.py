import asyncio
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message

from bot.api.client import ChatNotLinkedError, NothingToUndoError, SpendlogClient
from bot.keyboards import (
    TxDeleteCallback,
    confirm_delete_keyboard,
    last_transactions_keyboard,
)
from bot.texts import ERR_NOT_LINKED
from bot.utils.format import format_money

router = Router()


def _format_tx_row(idx: int, tx: dict, cats_map: dict[int, str], tz_name: str) -> str:
    dt = datetime.fromisoformat(tx["date"]).astimezone(ZoneInfo(tz_name))
    date_str = dt.strftime("%d.%m")
    sign = "+" if tx.get("type") == "income" else "−"
    amount_str = format_money(tx["amount"])
    cat_name = cats_map.get(tx["category_id"], "Категория")
    comment = f" · {tx['comment']}" if tx.get("comment") else ""
    return (
        f"{idx}. <code>{date_str}</code><b>{sign}{amount_str}</b> — {cat_name}{comment}"
    )


def _render_last_list(
    transactions: list[dict], cats_map: dict[int, str], tz_name: str
) -> str:
    lines = ["🧾 <b>Последние операции:</b>\n"]
    for idx, tx in enumerate(transactions, start=1):
        lines.append(_format_tx_row(idx, tx, cats_map, tz_name))
    lines.append("\nНажмите на операцию ниже, чтобы удалить:")
    return "\n".join(lines)


@router.message(Command("last"))
async def cmd_last(message: Message, api: SpendlogClient) -> None:
    try:
        transactions, categories, settings = await asyncio.gather(
            api.get_recent_transactions(message.chat.id, limit=5),
            api.get_categories(message.chat.id),
            api.get_settings(message.chat.id),
        )
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    if not transactions:
        await message.answer("Операций пока нет.")
        return

    cats_map = {c["id"]: c["name"] for c in categories}
    tz_name = settings.get("timezone") or "Europe/Moscow"
    await message.answer(
        _render_last_list(transactions, cats_map, tz_name),
        reply_markup=last_transactions_keyboard(transactions),
    )


@router.callback_query(TxDeleteCallback.filter(F.step == "ask"))
async def handle_delete_ask(
    callback: CallbackQuery, callback_data: TxDeleteCallback
) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    await callback.message.edit_text(
        "Удалить выбранную операцию? Это действие необратимо.",
        reply_markup=confirm_delete_keyboard(callback_data.tx_id),
    )
    await callback.answer()


@router.callback_query(TxDeleteCallback.filter(F.step == "back"))
async def handle_delete_back(callback: CallbackQuery, api: SpendlogClient) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    try:
        transactions, categories, settings = await asyncio.gather(
            api.get_recent_transactions(callback.message.chat.id, limit=5),
            api.get_categories(callback.message.chat.id),
            api.get_settings(callback.message.chat.id),
        )
    except ChatNotLinkedError:
        await callback.answer(ERR_NOT_LINKED, show_alert=True)
        return

    if not transactions:
        await callback.message.edit_text("Операций больше нет.")
        await callback.answer()
        return

    cats_map = {c["id"]: c["name"] for c in categories}
    tz_name = settings.get("timezone") or "Europe/Moscow"
    await callback.message.edit_text(
        _render_last_list(transactions, cats_map, tz_name),
        reply_markup=last_transactions_keyboard(transactions),
    )
    await callback.answer()


@router.callback_query(TxDeleteCallback.filter(F.step == "confirm"))
async def handle_delete_confirm(
    callback: CallbackQuery,
    callback_data: TxDeleteCallback,
    api: SpendlogClient,
) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    try:
        await api.delete_transaction(callback.message.chat.id, callback_data.tx_id)
    except ChatNotLinkedError:
        await callback.answer(ERR_NOT_LINKED, show_alert=True)
        return
    except NothingToUndoError:
        await callback.message.edit_text("Операция уже удалена или не найдена.")
        await callback.answer()
        return

    await callback.message.edit_text("🗑 Операция удалена.")
    await callback.answer("Удалено")


@router.message(Command("find"))
async def cmd_find(
    message: Message, command: CommandObject, api: SpendlogClient
) -> None:
    query = (command.args or "").strip()
    if not query:
        await message.answer(
            "Укажите слово для поиска, например: <code>/find кофе</code>"
        )
        return

    try:
        categories, settings = await asyncio.gather(
            api.get_categories(message.chat.id),
            api.get_settings(message.chat.id),
        )
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    tz_name = settings.get("timezone") or "Europe/Moscow"
    tz = ZoneInfo(tz_name)
    now_local = datetime.now(tz)
    # Поиск за текущий месяц (или последние 30 дней — по плану «за период»)
    period_start = now_local.replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    ).astimezone(UTC)
    period_end = now_local.astimezone(UTC) + timedelta(minutes=1)

    result = await api.search_transactions(
        chat_id=message.chat.id,
        query=query,
        date_from=period_start,
        date_to=period_end,
    )

    items = result.get("items", [])
    if not items:
        await message.answer(
            f"По запросу «<b>{query}</b>» в этом месяце ничего не найдено."
        )
        return

    cats_map = {c["id"]: c["name"] for c in categories}
    lines = [f"🔍 <b>Поиск «{query}» за текущий месяц:</b>\n"]
    for idx, tx in enumerate(items[:15], start=1):
        lines.append(_format_tx_row(idx, tx, cats_map, tz_name))

    expense_total = Decimal(str(result.get("expense_total", "0")))
    income_total = Decimal(str(result.get("income_total", "0")))
    lines.append("")
    if expense_total > 0:
        lines.append(f"Всего расходов: <b>{format_money(expense_total)}</b>")
    if income_total > 0:
        lines.append(f"Всего доходов: <b>{format_money(income_total)}</b>")
    if result.get("total_count", 0) > len(items[:15]):
        lines.append(f"<i>Показаны первые 15 из {result['total_count']}</i>")

    await message.answer("\n".join(lines))
