import secrets
from typing import Annotated

from fastapi import Depends, Header

from spendlog.core.deps import SettingsDep, UowDep
from spendlog.domain.exceptions import UnauthorizedError
from spendlog.services.telegram import TelegramService


def verify_bot_secret(
    x_bot_secret: Annotated[str, Header()], settings: SettingsDep
) -> None:
    if not secrets.compare_digest(x_bot_secret, settings.bot_api_secret):
        raise UnauthorizedError("Invalid bot secret")


BotAuthDep = Annotated[None, Depends(verify_bot_secret)]


def get_telegram_service(uow: UowDep) -> TelegramService:
    return TelegramService(uow)


TelegramServiceDep = Annotated[TelegramService, Depends(get_telegram_service)]
