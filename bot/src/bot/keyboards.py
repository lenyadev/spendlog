from typing import Any

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


class CategoryCallback(CallbackData, prefix="cat"):
    category_id: int


class ActionCallback(CallbackData, prefix="act"):
    name: str  # "cancel" | "undo"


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


def undo_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="↩️ Отменить",
        callback_data=ActionCallback(name="undo"),
    )
    return builder.as_markup()
