import asyncio
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError

from bot.api.client import SpendlogClient

logger = logging.getLogger(__name__)

CHECK_INTERVAL_SECONDS = 60  # проверяем раз в минуту


async def dispatch_pending_notifications(bot: Bot, api: SpendlogClient) -> None:
    pending = await api.get_pending_notifications()
    for item in pending:
        chat_id = item["chat_id"]
        try:
            await bot.send_message(chat_id=chat_id, text=item["text"])
        except TelegramForbiddenError:
            logger.info("Bot blocked by chat_id=%s, unlinking", chat_id)
            await api.unlink_chat(chat_id)
            continue
        except Exception:
            logger.exception(
                "Failed to send notification kind=%s to chat_id=%s",
                item.get("kind"),
                chat_id,
            )
            continue

        await api.ack_notification(
            chat_id=chat_id,
            kind=item["kind"],
            period_key=item["period_key"],
        )
        await asyncio.sleep(0.05)


async def notifications_loop(bot: Bot, api: SpendlogClient) -> None:
    while True:
        try:
            await dispatch_pending_notifications(bot, api)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Error in notifications loop")

        await asyncio.sleep(CHECK_INTERVAL_SECONDS)
