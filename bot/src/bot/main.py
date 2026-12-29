import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode

from bot.api.client import SpendlogClient
from bot.handlers import expense, start, undo
from bot.services.scheduler import weekly_summary_loop
from bot.settings import get_settings


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    settings = get_settings()

    session = AiohttpSession(proxy=settings.proxy_url) if settings.proxy_url else None
    bot = Bot(
        token=settings.bot_token.get_secret_value(),
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    api = SpendlogClient(
        base_url=settings.api_url,
        bot_secret=settings.bot_api_secret,
    )

    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(undo.router)
    dp.include_router(expense.router)  # общий текстовый хендлер всегда последним

    summary_task = asyncio.create_task(weekly_summary_loop(bot, api))
    try:
        await dp.start_polling(bot, api=api)
    finally:
        summary_task.cancel()
        await asyncio.gather(summary_task, return_exceptions=True)
        await api.close()
        await bot.session.close()
