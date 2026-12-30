from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from spendlog.core.deps import SettingsDep
from spendlog.core.deps.auth import CurrentUserDep
from spendlog.core.deps.telegram import BotAuthDep, TelegramServiceDep
from spendlog.domain.enums import TransactionType
from spendlog.routers.goals import build_goal_read
from spendlog.schemas.budget import BudgetsOverview
from spendlog.schemas.category import CategoryRead, CategorySuggestResponse
from spendlog.schemas.goal import ContributionCreate, ContributionRead, GoalRead
from spendlog.schemas.report import CategoryReport, ReportFilters
from spendlog.schemas.telegram import (
    BotDigestResponse,
    BotGoalContributionCreate,
    BotLinkRequest,
    BotSettingsResponse,
    BotTemplateFromTransactionCreate,
    BotTransactionAmountUpdate,
    BotTransactionCreate,
    BotTransactionResponse,
    BotTransactionSearchResponse,
    LinkCodeResponse,
    TelegramStatusResponse,
    WeeklySummaryAckRequest,
    WeeklySummaryItem,
)
from spendlog.schemas.transaction import TransactionCreate, TransactionRead
from spendlog.schemas.transaction_template import TemplateRead
from spendlog.services.report_exporter import ExportFormat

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


@router.get("/bot/templates", response_model=list[TemplateRead])
async def bot_list_templates(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
) -> list[TemplateRead]:
    templates = await service.list_templates(chat_id)
    return [TemplateRead.model_validate(t) for t in templates]


@router.get("/bot/digest", response_model=BotDigestResponse)
async def bot_get_digest(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
) -> BotDigestResponse:
    return await service.get_digest(chat_id)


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
    tx, warning = await service.create_transaction_with_warning(
        chat_id=payload.chat_id,
        data=tx_data,
        idempotency_key=payload.idempotency_key,
        tag_names=payload.tags,
    )
    return BotTransactionResponse.model_validate(tx).model_copy(
        update={"budget_warning": warning}
    )


@router.delete(
    "/bot/transactions/last",
    response_model=TransactionRead,
)
async def bot_undo_last_transaction(
    chat_id: Annotated[int, Query()], service: TelegramServiceDep, _: BotAuthDep
) -> TransactionRead:
    tx = await service.undo_last_transaction(chat_id)
    return TransactionRead.model_validate(tx)


@router.get("/bot/transactions", response_model=list[TransactionRead])
async def bot_list_recent_transactions(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
    limit: Annotated[int, Query(ge=1, le=20)] = 5,
) -> list[TransactionRead]:
    items = await service.list_recent_transactions(chat_id, limit=limit)
    return [TransactionRead.model_validate(tx) for tx in items]


@router.get("/bot/transactions/search", response_model=BotTransactionSearchResponse)
async def bot_search_transactions(
    chat_id: Annotated[int, Query()],
    q: Annotated[str, Query(min_length=1, max_length=100)],
    service: TelegramServiceDep,
    _: BotAuthDep,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
) -> BotTransactionSearchResponse:
    items, total = await service.search_transactions(
        chat_id, query=q, date_from=date_from, date_to=date_to, limit=limit
    )
    expense_total = sum(
        (tx.amount for tx in items if tx.type == TransactionType.EXPENSE),
        Decimal("0.00"),
    )
    income_total = sum(
        (tx.amount for tx in items if tx.type == TransactionType.INCOME),
        Decimal("0.00"),
    )
    return BotTransactionSearchResponse(
        query=q.strip(),
        items=[TransactionRead.model_validate(tx) for tx in items],
        total_count=total,
        expense_total=expense_total,
        income_total=income_total,
    )


@router.get("/bot/export")
async def bot_export_report(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
    fmt: ExportFormat = "xlsx",
    date_from: date | None = None,
    date_to: date | None = None,
) -> Response:
    artifact = await service.export_report(
        chat_id=chat_id,
        fmt=fmt,
        date_from=date_from,
        date_to=date_to,
    )
    return Response(
        content=artifact.content,
        media_type=artifact.media_type,
        headers={"Content-Disposition": f'attachment; filename="{artifact.filename}"'},
    )


@router.post(
    "/bot/templates/from-transaction",
    response_model=TemplateRead,
    status_code=status.HTTP_201_CREATED,
)
async def bot_create_template_from_transaction(
    payload: BotTemplateFromTransactionCreate,
    service: TelegramServiceDep,
    _: BotAuthDep,
) -> TemplateRead:
    tpl = await service.create_template_from_transaction(
        chat_id=payload.chat_id,
        transaction_id=payload.transaction_id,
        name=payload.name,
    )
    return TemplateRead.model_validate(tpl)


@router.delete(
    "/bot/transactions/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def bot_delete_transaction(
    transaction_id: int,
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
) -> None:
    await service.delete_transaction(chat_id, transaction_id)


@router.get("/bot/categories/suggest", response_model=CategorySuggestResponse)
async def bot_suggest_category(
    chat_id: Annotated[int, Query()],
    comment: Annotated[str, Query(min_length=1)],
    service: TelegramServiceDep,
    _: BotAuthDep,
    amount: Annotated[Decimal | None, Query(gt=0)] = None,
    date: Annotated[datetime | None, Query()] = None,
    type: Annotated[TransactionType | None, Query()] = None,
) -> CategorySuggestResponse:
    return await service.suggest_category(
        chat_id=chat_id,
        comment=comment,
        amount=amount,
        occurred_at=date,
        tx_type=type,
    )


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


@router.get("/bot/settings", response_model=BotSettingsResponse)
async def bot_get_settings(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    settings: SettingsDep,
    _: BotAuthDep,
) -> BotSettingsResponse:
    tz = await service.get_user_timezone(
        chat_id, default_tz=str(settings.default_timezone)
    )
    return BotSettingsResponse(timezone=tz)


@router.patch(
    "/bot/transactions/{transaction_id}", response_model=BotTransactionResponse
)
async def bot_update_transaction_amount(
    transaction_id: int,
    payload: BotTransactionAmountUpdate,
    service: TelegramServiceDep,
) -> BotTransactionResponse:
    tx, warning = await service.update_transaction_amount_with_warning(
        chat_id=payload.chat_id, transaction_id=transaction_id, amount=payload.amount
    )
    return BotTransactionResponse.model_validate(tx).model_copy(
        update={"budget_warning": warning}
    )


@router.post(
    "/bot/summaries/ack",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def bot_ack_summary(
    payload: WeeklySummaryAckRequest, service: TelegramServiceDep, _: BotAuthDep
) -> None:
    await service.ack_weekly_summary(payload.chat_id, payload.week_key)


@router.get("/bot/reports/categories", response_model=CategoryReport)
async def bot_categories_report(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
    date_from: date | None = None,
    date_to: date | None = None,
    type: TransactionType = TransactionType.EXPENSE,
) -> CategoryReport:
    filters = ReportFilters(date_from=date_from, date_to=date_to, type=type)
    return await service.get_categories_report(chat_id, filters)


@router.get("/bot/budgets", response_model=BudgetsOverview)
async def bot_budgets_overview(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
    month: str | None = None,
) -> BudgetsOverview:
    return await service.get_budgets_overview(chat_id, month)


@router.get("/bot/goals", response_model=list[GoalRead])
async def bot_list_goals(
    chat_id: Annotated[int, Query()],
    service: TelegramServiceDep,
    _: BotAuthDep,
) -> list[GoalRead]:
    goals = await service.list_goals(chat_id)
    return [build_goal_read(g) for g in goals]


@router.post(
    "/bot/goals/{goal_id}/contributions",
    response_model=ContributionRead,
    status_code=status.HTTP_201_CREATED,
)
async def bot_add_goal_contribution(
    goal_id: int,
    payload: BotGoalContributionCreate,
    service: TelegramServiceDep,
    _: BotAuthDep,
) -> ContributionRead:
    data = ContributionCreate(
        amount=payload.amount,
        date=payload.date,
        comment=payload.comment,
    )
    contrib = await service.add_goal_contribution(payload.chat_id, goal_id, data)
    return ContributionRead.model_validate(contrib)
