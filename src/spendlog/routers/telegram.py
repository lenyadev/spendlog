from typing import Annotated

from fastapi import APIRouter, Query, status

from spendlog.core.deps.auth import CurrentUserDep
from spendlog.core.deps.telegram import BotAuthDep, TelegramServiceDep
from spendlog.schemas.category import CategoryRead
from spendlog.schemas.telegram import (
    BotLinkRequest,
    BotTransactionCreate,
    LinkCodeResponse,
    TelegramStatusResponse,
    WeeklySummaryAckRequest,
    WeeklySummaryItem,
)
from spendlog.schemas.transaction import TransactionCreate, TransactionRead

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


# --- Внутренние эндпоинты для сервиса бота (X-Bot-Secret) ---


@router.post(
    "/bot/link",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def bot_link_chat(
    payload: BotLinkRequest, service: TelegramServiceDep, _: BotAuthDep
) -> None:
    __ = await service.link_chat(
        code=payload.code,
        chat_id=payload.chat_id,
        username=payload.username,
    )


@router.delete(
    "/bot/link/{chat_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def bot_unlink_chat(
    chat_id: int, service: TelegramServiceDep, _: BotAuthDep
) -> None:
    await service.unlink_by_chat(chat_id)


@router.get(
    "/bot/categories",
    response_model=list[CategoryRead],
)
async def bot_list_categories(
    chat_id: Annotated[int, Query()], service: TelegramServiceDep, _: BotAuthDep
) -> list[CategoryRead]:
    categories = await service.list_categories(chat_id)
    return [CategoryRead.model_validate(c) for c in categories]


@router.post(
    "/bot/transactions",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
)
async def bot_create_transaction(
    payload: BotTransactionCreate, service: TelegramServiceDep, _: BotAuthDep
) -> TransactionRead:
    tx_data = TransactionCreate(
        category_id=payload.category_id,
        amount=payload.amount,
        date=payload.date,
        comment=payload.comment,
        type=payload.type,
    )
    tx = await service.create_transaction(
        chat_id=payload.chat_id,
        data=tx_data,
        idempotency_key=payload.idempotency_key,
    )
    return TransactionRead.model_validate(tx)


@router.delete(
    "/bot/transactions/last",
    response_model=TransactionRead,
)
async def bot_undo_last_transaction(
    chat_id: Annotated[int, Query()], service: TelegramServiceDep, _: BotAuthDep
) -> TransactionRead:
    tx = await service.undo_last_transaction(chat_id)
    return TransactionRead.model_validate(tx)


@router.get(
    "/bot/summaries/pending",
    response_model=list[WeeklySummaryItem],
)
async def bot_get_pending_summaries(
    week_key: Annotated[str, Query(min_length=1, max_length=16)],
    service: TelegramServiceDep,
    _: BotAuthDep,
) -> list[WeeklySummaryItem]:
    return await service.get_pending_weekly_summaries(week_key)


@router.post(
    "/bot/summaries/ack",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def bot_ack_summary(
    payload: WeeklySummaryAckRequest, service: TelegramServiceDep, _: BotAuthDep
) -> None:
    await service.ack_weekly_summary(payload.chat_id, payload.week_key)
