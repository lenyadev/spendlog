import asyncio
import logging

import httpx
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, ErrorEvent, Message

from bot.api.client import BotApiError, SpendlogClient
from bot.handlers import (
    budget,
    digest,
    expense,
    export,
    goals,
    history,
    start,
    stats,
    templates,
    undo,
)
from bot.services.scheduler import notifications_loop
from bot.settings import get_settings
from bot.texts import ERR_INTERNAL, ERR_SERVER_UNAVAILABLE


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

    @dp.error()
    async def global_error_handler(event: ErrorEvent) -> None:
        logging.exception(
            "Unhandled error while processing update", exc_info=event.exception
        )

        msg = None
        if event.update.message:
            msg = event.update.message
        elif event.update.callback_query and event.update.callback_query.message:
            msg = event.update.callback_query.message
            await event.update.callback_query.answer()

        if not isinstance(msg, Message):
            return

        if isinstance(event.exception, (httpx.HTTPError, BotApiError)):
            await msg.answer(ERR_SERVER_UNAVAILABLE)
        else:
            await msg.answer(ERR_INTERNAL)

    dp.include_router(start.router)
    dp.include_router(undo.router)
    dp.include_router(stats.router)
    dp.include_router(budget.router)
    dp.include_router(history.router)
    dp.include_router(export.router)
    dp.include_router(goals.router)
    dp.include_router(templates.router)
    dp.include_router(digest.router)
    dp.include_router(expense.router)  # общий текстовый хендлер всегда последним

    await bot.set_my_commands(
        [
            BotCommand(command="digest", description="Сводка, баланс и инсайты"),
            BotCommand(command="stats", description="График расходов"),
            BotCommand(command="budget", description="Остаток бюджета"),
            BotCommand(command="last", description="Последние 5 операций"),
            BotCommand(command="find", description="Поиск операций за месяц"),
            BotCommand(command="export", description="Выгрузить отчёт в Excel или PDF"),
            BotCommand(command="goals", description="Цели накоплений"),
            BotCommand(command="templates", description="Быстрые шаблоны"),
            BotCommand(command="undo", description="Отменить последнюю операцию"),
            BotCommand(command="cancel", description="Отменить текущее действие"),
            BotCommand(command="link", description="Привязать аккаунт"),
            BotCommand(command="unlink", description="Отвязать аккаунт"),
            BotCommand(command="help", description="Справка"),
        ]
    )

    notifications_task = asyncio.create_task(notifications_loop(bot, api))
    try:
        await dp.start_polling(bot, api=api)
    finally:
        notifications_task.cancel()
        await asyncio.gather(notifications_task, return_exceptions=True)
        await api.close()
        await bot.session.close()
