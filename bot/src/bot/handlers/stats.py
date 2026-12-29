import asyncio
from datetime import UTC, datetime, timedelta

from aiogram import Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    InputMediaPhoto,
    Message,
)

from bot.api.client import ChatNotLinkedError, SpendlogClient
from bot.keyboards import StatsPeriodCallback, stats_period_keyboard
from bot.services.charts import render_expenses_donut
from bot.texts import ERR_NOT_LINKED, stats_caption, stats_empty, stats_title

router = Router()


async def _build_stats_photo(
    chat_id: int, days: int, api: SpendlogClient
) -> tuple[BufferedInputFile | None, str]:
    date_to = datetime.now(UTC).date()
    date_from = date_to - timedelta(days=days - 1)

    report = await api.get_categories_report(
        chat_id=chat_id,
        date_from=date_from.isoformat(),
        date_to=date_to.isoformat(),
    )
    items = report.get("items", [])
    if not items:
        return None, stats_empty(days)

    title = stats_title(date_from, date_to)
    png_bytes = await asyncio.to_thread(
        render_expenses_donut, items, report["total"], title
    )
    caption = stats_caption(title, report["total"])
    return BufferedInputFile(png_bytes, filename="stats.png"), caption


@router.message(Command("stats"))
async def cmd_stats(message: Message, api: SpendlogClient) -> None:
    try:
        photo, caption = await _build_stats_photo(message.chat.id, 30, api)
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    if photo is None:
        await message.answer(caption)
        return

    await message.answer_photo(
        photo=photo,
        caption=caption,
        reply_markup=stats_period_keyboard(30),
    )


@router.callback_query(StatsPeriodCallback.filter())
async def cb_stats_period(
    callback: CallbackQuery,
    callback_data: StatsPeriodCallback,
    api: SpendlogClient,
) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    days = callback_data.days
    photo, caption = await _build_stats_photo(callback.message.chat.id, days, api)
    if photo is None:
        await callback.answer(caption, show_alert=True)
        return

    try:
        await callback.message.edit_media(
            media=InputMediaPhoto(media=photo, caption=caption),
            reply_markup=stats_period_keyboard(days),
        )
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc):
            raise
    await callback.answer()
