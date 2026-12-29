from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.settings import get_settings

router = Router()


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Привет")


@router.message(F.text)
async def echo(message: Message) -> None:
    await message.answer(message.text)


async def main() -> None:
    settings = get_settings()
    session = AiohttpSession(proxy=settings.proxy_url) if settings.proxy_url else None
    bot = Bot(token=settings.bot_token.get_secret_value(), session=session)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)
