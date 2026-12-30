from aiogram import Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.api.client import (
    InvalidLinkCodeError,
    NothingToUndoError,
    SpendlogClient,
)
from bot.texts import (
    ERR_INVALID_CODE,
    HELP_TEXT,
    MSG_ACTION_CANCELLED,
    MSG_ALREADY_UNLINKED,
    MSG_LINK_USAGE,
    MSG_LINKED,
    MSG_UNLINKED,
    WELCOME_TEXT,
)

router = Router()


async def _do_link(message: Message, code: str, api: SpendlogClient) -> None:
    username = message.from_user.username if message.from_user else None
    try:
        await api.link_chat(code=code, chat_id=message.chat.id, username=username)
    except InvalidLinkCodeError:
        await message.answer(ERR_INVALID_CODE)
        return
    await message.answer(MSG_LINKED)


@router.message(CommandStart())
async def cmd_start(
    message: Message, command: CommandObject, api: SpendlogClient
) -> None:
    if command.args:
        await _do_link(message, command.args.strip(), api)
        return
    await message.answer(WELCOME_TEXT)


@router.message(Command("link"))
async def cmd_link(
    message: Message, command: CommandObject, api: SpendlogClient
) -> None:
    if not command.args:
        await message.answer(MSG_LINK_USAGE)
        return
    await _do_link(message, command.args.strip(), api)


@router.message(Command("unlink"))
async def cmd_unlink(message: Message, api: SpendlogClient) -> None:
    try:
        await api.unlink_chat(message.chat.id)
    except NothingToUndoError:
        await message.answer(MSG_ALREADY_UNLINKED)
        return
    await message.answer(MSG_UNLINKED)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP_TEXT)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(MSG_ACTION_CANCELLED)
