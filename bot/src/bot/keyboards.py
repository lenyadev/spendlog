from typing import Any

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.utils.format import format_money


class CategoryCallback(CallbackData, prefix="cat"):
    category_id: int


class ActionCallback(CallbackData, prefix="act"):
    name: str  # "cancel" | "undo"


class TemplateCallback(CallbackData, prefix="tpl"):
    template_id: int


class StatsPeriodCallback(CallbackData, prefix="stats"):
    days: int  # 7 | 30


class GoalContributeCallback(CallbackData, prefix="goal"):
    goal_id: int


class TxDeleteCallback(CallbackData, prefix="txdel"):
    step: str  # "ask" | "confirm" | "back"
    tx_id: int


class SaveTemplateCallback(CallbackData, prefix="savetpl"):
    tx_id: int


class ExportFormatCallback(CallbackData, prefix="exp"):
    fmt: str  # "xlsx" | "pdf"


def export_format_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="📊 Excel (.xlsx)",
        callback_data=ExportFormatCallback(fmt="xlsx"),
    )
    builder.button(
        text="📄 PDF (.pdf)",
        callback_data=ExportFormatCallback(fmt="pdf"),
    )
    builder.adjust(2)
    return builder.as_markup()


def undo_keyboard(tx_id: int | None = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="↩️ Отменить",
        callback_data=ActionCallback(name="undo"),
    )
    if tx_id is not None:
        builder.button(
            text="📌 Сохранить как шаблон",
            callback_data=SaveTemplateCallback(tx_id=tx_id),
        )
    builder.adjust(2)
    return builder.as_markup()


def last_transactions_keyboard(
    transactions: list[dict[str, Any]],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for idx, tx in enumerate(transactions, start=1):
        label = tx.get("comment") or f"{format_money(tx['amount'])}"
        builder.button(
            text=f"🗑 {idx}. {label[:20]}",
            callback_data=TxDeleteCallback(step="ask", tx_id=tx["id"]),
        )
    builder.adjust(1)
    return builder.as_markup()


def confirm_delete_keyboard(tx_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="✅ Да, удалить",
        callback_data=TxDeleteCallback(step="confirm", tx_id=tx_id),
    )
    builder.button(
        text="↩️ Назад",
        callback_data=TxDeleteCallback(step="back", tx_id=tx_id),
    )
    builder.adjust(2)
    return builder.as_markup()


def categories_keyboard(categories: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.button(
            text=cat["name"],
            callback_data=CategoryCallback(category_id=cat["id"]),
        )
    builder.adjust(2)
    builder.row()
    builder.button(
        text="Отмена",
        callback_data=ActionCallback(name="cancel"),
    )
    return builder.as_markup()


def stats_period_keyboard(active_days: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for days, label in ((7, "7 дней"), (30, "30 дней")):
        prefix = "• " if days == active_days else ""
        builder.button(
            text=f"{prefix}{label}",
            callback_data=StatsPeriodCallback(days=days),
        )
    builder.adjust(2)
    return builder.as_markup()


def goals_keyboard(goals: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for g in goals:
        if g.get("status") != "achieved":
            builder.button(
                text=f"+ Пополнить «{g['name']}»",
                callback_data=GoalContributeCallback(goal_id=g["id"]),
            )
    builder.adjust(1)
    return builder.as_markup()


def templates_keyboard(templates: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for t in templates:
        sign = "+" if t.get("type") == "income" else ""
        amount_str = format_money(t["amount"])
        builder.button(
            text=f"{t['name']} — {sign}{amount_str}",
            callback_data=TemplateCallback(template_id=t["id"]),
        )
    builder.adjust(1)
    return builder.as_markup()
