import asyncio
import logging
from datetime import UTC, datetime
from typing import Any

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError

from bot.api.client import SpendlogClient

logger = logging.getLogger(__name__)

CHECK_INTERVAL_SECONDS = 900  # 15 минут
SUMMARY_WEEKDAY = 6  # Воскресенье (0 = понедельник, 6 = воскресенье)
SUMMARY_HOUR_UTC = 18  # 18:00 UTC = 21:00 MSK


def _format_weekly_summary(item: dict[str, Any]) -> str:
    total = item["total_spent"]
    top = item.get("top_categories", [])
    if not top:
        return (
            "📊 <b>Итоги недели</b>\n\n"
            f"Всего потрачено: <b>{total}</b>\n"
            "За последние 7 дней расходов не было."
        )

    lines = [
        "📊 <b>Итоги недели</b>\n",
        f"Всего потрачено: <b>{total}</b>\n",
        "<b>Топ категорий:</b>",
    ]
    for idx, cat in enumerate(top, start=1):
        lines.append(f"{idx}. {cat['category_name']} — <b>{cat['amount']}</b>")
    return "\n".join(lines)


async def send_pending_weekly_summaries(
    bot: Bot, api: SpendlogClient, week_key: str
) -> None:
    pending = await api.get_pending_summaries(week_key)
    for item in pending:
        chat_id = item["chat_id"]
        text = _format_weekly_summary(item)
        try:
            await bot.send_message(chat_id=chat_id, text=text)
        except TelegramForbiddenError:
            # Пользователь заблокировал бота -> отвязываем чат, чтобы не слать впустую
            logger.info("Bot blocked by chat_id=%s, unlinking", chat_id)
            await api.unlink_chat(chat_id)
            continue
        except Exception:
            logger.exception("Failed to send weekly summary to chat_id=%s", chat_id)
            continue

        await api.ack_summary(chat_id=chat_id, week_key=week_key)
        await asyncio.sleep(0.05)


async def weekly_summary_loop(bot: Bot, api: SpendlogClient) -> None:
    while True:
        try:
            now = datetime.now(UTC)
            if now.weekday() == SUMMARY_WEEKDAY and now.hour >= SUMMARY_HOUR_UTC:
                week_key = now.strftime("%G-W%V")
                await send_pending_weekly_summaries(bot, api, week_key)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Error in weekly summary loop")

        await asyncio.sleep(CHECK_INTERVAL_SECONDS)
