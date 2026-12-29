from contextlib import suppress

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.api.client import (
    ChatNotLinkedError,
    NothingToUndoError,
    SpendlogClient,
)
from bot.keyboards import ActionCallback
from bot.texts import ERR_NOT_LINKED, ERR_NOTHING_TO_UNDO, tx_undone

router = Router()


async def _perform_undo(chat_id: int, api: SpendlogClient) -> str:
    try:
        tx = await api.undo_last_transaction(chat_id)
    except ChatNotLinkedError:
        return ERR_NOT_LINKED
    except NothingToUndoError:
        return ERR_NOTHING_TO_UNDO
    return tx_undone(tx["amount"], tx.get("comment"))


@router.message(Command("undo"))
async def cmd_undo(message: Message, api: SpendlogClient) -> None:
    reply = await _perform_undo(message.chat.id, api)
    await message.answer(reply)


@router.callback_query(ActionCallback.filter(F.name == "undo"))
async def cb_undo(callback: CallbackQuery, api: SpendlogClient) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    reply = await _perform_undo(callback.message.chat.id, api)
    with suppress(TelegramBadRequest):
        await callback.message.edit_text(reply)
    await callback.answer()
