from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.api.client import (
    ChatNotLinkedError,
    NothingToUndoError,
    SpendlogClient,
)
from bot.keyboards import ActionCallback

router = Router()


async def _perform_undo(chat_id: int, api: SpendlogClient) -> str:
    try:
        tx = await api.undo_last_transaction(chat_id)
    except ChatNotLinkedError:
        return "Чат не привязан. Используйте /link <code>КОД</code>."
    except NothingToUndoError:
        return "Нет операций из бота для отмены."
    desc = f" ({tx['comment']})" if tx.get("comment") else ""
    return f"Отменено: <b>{tx['amount']}</b>{desc}"


@router.message(Command("undo"))
async def cmd_undo(message: Message, api: SpendlogClient) -> None:
    reply = await _perform_undo(message.chat.id, api)
    await message.answer(reply)


@router.callback_query(ActionCallback.filter(F.name == "undo"))
async def cb_undo(callback: CallbackQuery, api: SpendlogClient) -> None:
    if not callback.message:
        await callback.answer()
        return
    reply = await _perform_undo(callback.message.chat.id, api)
    await callback.message.edit_text(reply)
    await callback.answer()
