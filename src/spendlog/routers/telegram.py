from fastapi import APIRouter, status

from spendlog.core.deps.auth import CurrentUserDep
from spendlog.core.deps.telegram import TelegramServiceDep
from spendlog.schemas.telegram import (
    LinkCodeResponse,
    TelegramNotificationSettingsRead,
    TelegramNotificationSettingsUpdate,
    TelegramStatusResponse,
)

router = APIRouter(prefix="/telegram", tags=["telegram"])


# --- Эндпоинты для веб-интерфейса (JWT) ---


@router.post(
    "/link-code",
    response_model=LinkCodeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_link_code(
    current_user: CurrentUserDep,
    service: TelegramServiceDep,
) -> LinkCodeResponse:
    link_code = await service.generate_link_code(current_user.id)
    return LinkCodeResponse(code=link_code.code, expires_at=link_code.expires_at)


@router.get("/status", response_model=TelegramStatusResponse)
async def get_telegram_status(
    current_user: CurrentUserDep,
    service: TelegramServiceDep,
) -> TelegramStatusResponse:
    link = await service.get_status(current_user.id)
    if link is None:
        return TelegramStatusResponse(linked=False)
    return TelegramStatusResponse(linked=True, username=link.username)


@router.delete("/link", status_code=status.HTTP_204_NO_CONTENT)
async def unlink_telegram(
    current_user: CurrentUserDep,
    service: TelegramServiceDep,
) -> None:
    await service.unlink_by_user(current_user.id)


@router.get("/notifications", response_model=TelegramNotificationSettingsRead)
async def get_telegram_notifications(
    current_user: CurrentUserDep,
    service: TelegramServiceDep,
) -> TelegramNotificationSettingsRead:
    user, link = await service.get_notification_settings(current_user.id)
    return TelegramNotificationSettingsRead(
        timezone=user.timezone,
        notify_time=link.notify_time,
        daily_summary_enabled=link.daily_summary_enabled,
        weekly_summary_enabled=link.weekly_summary_enabled,
        empty_day_reminder_enabled=link.empty_day_reminder_enabled,
        recurring_reminder_enabled=link.recurring_reminder_enabled,
        limit_warning_enabled=link.limit_warning_enabled,
    )


@router.patch("/notifications", response_model=TelegramNotificationSettingsRead)
async def update_telegram_notifications(
    payload: TelegramNotificationSettingsUpdate,
    current_user: CurrentUserDep,
    service: TelegramServiceDep,
) -> TelegramNotificationSettingsRead:
    user, link = await service.update_notification_settings(current_user.id, payload)
    return TelegramNotificationSettingsRead(
        timezone=user.timezone,
        notify_time=link.notify_time,
        daily_summary_enabled=link.daily_summary_enabled,
        weekly_summary_enabled=link.weekly_summary_enabled,
        empty_day_reminder_enabled=link.empty_day_reminder_enabled,
        recurring_reminder_enabled=link.recurring_reminder_enabled,
        limit_warning_enabled=link.limit_warning_enabled,
    )
