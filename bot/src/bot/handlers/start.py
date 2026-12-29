from aiogram import Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import Message

from bot.api.client import (
    InvalidLinkCodeError,
    NothingToUndoError,
    SpendlogClient,
)

router = Router()

HELP_TEXT = (
    "<b>Spendlog Bot</b>\n\n"
    "• Отправьте расход в формате <code>Кофе 250</code> или <code>250 обед</code>\n"
    "• /link <code>КОД</code> — привязать аккаунт (код в настройках профиля)\n"
    "• /unlink — отвязать чат\n"
    "• /undo — отменить последнюю добавленную операцию"
)


async def _do_link(message: Message, code: str, api: SpendlogClient) -> None:
    username = message.from_user.username if message.from_user else None
    try:
        await api.link_chat(code=code, chat_id=message.chat.id, username=username)
    except InvalidLinkCodeError:
        await message.answer(
            "Код неверный или истёк. Сгенерируйте новый в настройках Spendlog."
        )
        return
    await message.answer(
        "Чат привязан! Теперь можно записывать траты, например: <code>Кофе 250</code>"
    )


@router.message(CommandStart())
async def cmd_start(
    message: Message, command: CommandObject, api: SpendlogClient
) -> None:
    if command.args:
        await _do_link(message, command.args.strip(), api)
        return
    await message.answer(
        "Привет! Чтобы начать, привяжите аккаунт командой /link <code>КОД</code> "
        "(код можно получить в настройках Spendlog).\n\n" + HELP_TEXT
    )


@router.message(Command("link"))
async def cmd_link(
    message: Message, command: CommandObject, api: SpendlogClient
) -> None:
    if not command.args:
        await message.answer("Укажите код: <code>/link ABC123</code>")
        return
    await _do_link(message, command.args.strip(), api)


@router.message(Command("unlink"))
async def cmd_unlink(message: Message, api: SpendlogClient) -> None:
    try:
        await api.unlink_chat(message.chat.id)
    except NothingToUndoError:
        await message.answer("Этот чат и так не привязан.")
        return
    await message.answer("Чат отвязан от аккаунта Spendlog.")


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP_TEXT)
