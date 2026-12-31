import secrets
from typing import Annotated

from fastapi import Depends, Header

from spendlog.core.deps.session import SettingsDep
from spendlog.core.deps.uow import UowDep
from spendlog.domain.exceptions import UnauthorizedError
from spendlog.services.telegram import TelegramService
from spendlog.services.telegram_actions import TelegramActionService
from spendlog.services.telegram_notifications import TelegramNotificationService


def verify_bot_secret(
    x_bot_secret: Annotated[str, Header()], settings: SettingsDep
) -> None:
    if not secrets.compare_digest(x_bot_secret, settings.bot_api_secret):
        raise UnauthorizedError("Invalid bot secret")


BotAuthDep = Annotated[None, Depends(verify_bot_secret)]


def get_telegram_service(uow: UowDep) -> TelegramService:
    return TelegramService(uow)


def get_telegram_action_service(uow: UowDep) -> TelegramActionService:
    return TelegramActionService(uow)


def get_telegram_notification_service(uow: UowDep) -> TelegramNotificationService:
    return TelegramNotificationService(uow)


TelegramServiceDep = Annotated[TelegramService, Depends(get_telegram_service)]
TelegramActionServiceDep = Annotated[
    TelegramActionService, Depends(get_telegram_action_service)
]
TelegramNotificationServiceDep = Annotated[
    TelegramNotificationService, Depends(get_telegram_notification_service)
]
