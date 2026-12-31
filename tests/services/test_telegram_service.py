from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest

from spendlog.core.uow import UnitOfWork
from spendlog.domain.enums import LimitPeriodType, TransactionType
from spendlog.domain.exceptions import (
    BusinessRuleError,
    ForbiddenError,
    NotFoundError,
)
from spendlog.models import Category, TelegramLinkCode, User
from spendlog.schemas.budget import BudgetLimitUpsert
from spendlog.schemas.transaction import TransactionCreate
from spendlog.services.budget import BudgetService
from spendlog.services.telegram import TelegramService
from spendlog.services.telegram_actions import TelegramActionService
from spendlog.services.telegram_notifications import TelegramNotificationService
from spendlog.services.transaction import TransactionService


@pytest.fixture
def telegram_service(session) -> TelegramService:
    return TelegramService(UnitOfWork(session))


@pytest.fixture
def action_service(session) -> TelegramActionService:
    return TelegramActionService(UnitOfWork(session))


@pytest.fixture
def notification_service(session) -> TelegramNotificationService:
    return TelegramNotificationService(UnitOfWork(session))


@pytest.fixture
def tx_service(session) -> TransactionService:
    return TransactionService(UnitOfWork(session))


async def test_generate_and_link_chat(telegram_service: TelegramService, user: User):
    link_code = await telegram_service.generate_link_code(user.id)
    assert len(link_code.code) == 6
    assert link_code.expires_at > datetime.now(UTC)

    link = await telegram_service.link_chat(
        code=link_code.code.lower(),
        chat_id=100500,
        username="leo",
    )
    assert link.user_id == user.id
    assert link.chat_id == 100500

    status = await telegram_service.get_status(user.id)
    assert status is not None
    assert status.username == "leo"

    with pytest.raises(BusinessRuleError, match="Invalid or expired link code"):
        await telegram_service.link_chat(link_code.code, chat_id=999, username=None)


async def test_link_expired_code_raises(
    telegram_service: TelegramService, user: User, session
):
    expired = TelegramLinkCode(
        code="EXP123",
        user_id=user.id,
        expires_at=datetime.now(UTC) - timedelta(minutes=1),
    )
    session.add(expired)
    await session.flush()

    with pytest.raises(BusinessRuleError, match="Invalid or expired link code"):
        await telegram_service.link_chat("EXP123", chat_id=100500, username=None)


async def test_unlinked_chat_forbidden(action_service: TelegramActionService):
    with pytest.raises(ForbiddenError, match="Telegram chat is not linked"):
        await action_service.list_categories(chat_id=777777)

    with pytest.raises(ForbiddenError, match="Telegram chat is not linked"):
        await action_service.undo_last_transaction(chat_id=777777)


async def test_create_transaction_idempotency(
    telegram_service: TelegramService,
    action_service: TelegramActionService,
    user: User,
    category: Category,
):
    code = await telegram_service.generate_link_code(user.id)
    await telegram_service.link_chat(code.code, chat_id=100500, username=None)

    tx_data = TransactionCreate(
        category_id=category.id,
        amount=Decimal("250.00"),
        date=datetime(2026, 12, 29, 12, 0, tzinfo=UTC),
        comment="Кофе",
        type=TransactionType.EXPENSE,
    )

    tx1, _ = await action_service.create_transaction_with_warning(
        chat_id=100500,
        data=tx_data,
        idempotency_key="tg:100500:42",
    )
    tx2, _ = await action_service.create_transaction_with_warning(
        chat_id=100500,
        data=tx_data,
        idempotency_key="tg:100500:42",
    )
    assert tx1.id == tx2.id


async def test_undo_only_bot_transactions(
    telegram_service: TelegramService,
    action_service: TelegramActionService,
    tx_service: TransactionService,
    user: User,
    category: Category,
):
    code = await telegram_service.generate_link_code(user.id)
    await telegram_service.link_chat(code.code, chat_id=100500, username=None)

    base_data = TransactionCreate(
        category_id=category.id,
        amount=Decimal("100.00"),
        date=datetime(2026, 12, 29, 12, 0, tzinfo=UTC),
        comment="Web op",
        type=TransactionType.EXPENSE,
    )
    web_tx = await tx_service.create(user.id, base_data)

    bot_tx1, _ = await action_service.create_transaction_with_warning(
        chat_id=100500,
        data=base_data.model_copy(update={"comment": "Bot 1"}),
        idempotency_key="tg:100500:1",
    )
    bot_tx2, _ = await action_service.create_transaction_with_warning(
        chat_id=100500,
        data=base_data.model_copy(update={"comment": "Bot 2"}),
        idempotency_key="tg:100500:2",
    )

    undone1 = await action_service.undo_last_transaction(100500)
    assert undone1.id == bot_tx2.id

    undone2 = await action_service.undo_last_transaction(100500)
    assert undone2.id == bot_tx1.id

    with pytest.raises(NotFoundError, match="No bot transactions to undo"):
        await action_service.undo_last_transaction(100500)

    assert await tx_service.get(user.id, web_tx.id) is not None


async def test_weekly_summary_notification_and_ack(
    telegram_service: TelegramService,
    action_service: TelegramActionService,
    notification_service: TelegramNotificationService,
    user: User,
    category: Category,
):
    user.timezone = "UTC"
    code = await telegram_service.generate_link_code(user.id)
    link = await telegram_service.link_chat(code.code, chat_id=100500, username=None)
    link.notify_time = time(21, 0)
    link.weekly_summary_enabled = True

    tx_data = TransactionCreate(
        category_id=category.id,
        amount=Decimal("350.00"),
        date=datetime.now(UTC) - timedelta(hours=2),
        comment="Латте",
        type=TransactionType.EXPENSE,
    )
    await action_service.create_transaction_with_warning(
        chat_id=100500, data=tx_data, idempotency_key="tg:100500:10"
    )

    # Воскресенье 2027-01-03 в 21:15 UTC (в окне notify_time)
    sunday_now = datetime(2027, 1, 3, 21, 15, tzinfo=UTC)
    with patch("spendlog.services.telegram_notifications.datetime") as mock_dt:
        mock_dt.now.return_value = sunday_now
        mock_dt.combine = datetime.combine
        pending = await notification_service.get_pending()

    weekly = [item for item in pending if item.kind == "weekly_summary"]
    assert len(weekly) == 1
    assert weekly[0].chat_id == 100500
    assert "350" in weekly[0].text
    assert "Food" in weekly[0].text

    await notification_service.ack(100500, "weekly_summary", weekly[0].period_key)

    with patch("spendlog.services.telegram_notifications.datetime") as mock_dt:
        mock_dt.now.return_value = sunday_now + timedelta(minutes=5)
        mock_dt.combine = datetime.combine
        pending_after = await notification_service.get_pending()

    assert [item for item in pending_after if item.kind == "weekly_summary"] == []


async def test_create_transaction_resolves_tags_and_budget_warning(
    telegram_service: TelegramService,
    action_service: TelegramActionService,
    user: User,
    category: Category,
    session,
):
    code = await telegram_service.generate_link_code(user.id)
    await telegram_service.link_chat(code.code, chat_id=100500, username=None)

    budget_svc = BudgetService(UnitOfWork(session))
    await budget_svc.upsert_category(
        user,
        category.id,
        BudgetLimitUpsert(
            amount=Decimal("1000.00"),
            period_type=LimitPeriodType.MONTH,
            rollover=False,
        ),
        None,
    )

    tx_data = TransactionCreate(
        category_id=category.id,
        amount=Decimal("900.00"),
        date=datetime.now(UTC),
        comment="Ужин",
        type=TransactionType.EXPENSE,
    )
    tx, warning = await action_service.create_transaction_with_warning(
        chat_id=100500,
        data=tx_data,
        idempotency_key="tg:100500:77",
        tag_names=["Вечер", "#вечер", "Ресторан"],
    )

    assert len(tx.tags) == 2
    assert {t.name for t in tx.tags} == {"вечер", "ресторан"}
    assert warning is not None
    assert "100" in warning


async def test_suggest_category_by_history(
    telegram_service: TelegramService,
    action_service: TelegramActionService,
    user: User,
    category: Category,
):
    code = await telegram_service.generate_link_code(user.id)
    await telegram_service.link_chat(code.code, chat_id=100500, username=None)

    tx_data = TransactionCreate(
        category_id=category.id,
        amount=Decimal("450.00"),
        date=datetime.now(UTC),
        comment="Яндекс Такси",
        type=TransactionType.EXPENSE,
    )
    await action_service.create_transaction_with_warning(
        chat_id=100500,
        data=tx_data,
        idempotency_key="tg:100500:88",
    )

    suggested = await action_service.suggest_category(100500, "  яндекс такси ")
    assert suggested.category_id == category.id
    assert suggested.source == "history"
    assert suggested.confidence is None

    unknown = await action_service.suggest_category(100500, "Кинотеатр")
    assert unknown.category_id is None
    assert unknown.source is None
    assert unknown.confidence is None


async def test_get_digest_calculates_daily_budget(
    telegram_service: TelegramService,
    action_service: TelegramActionService,
    user: User,
    session,
):
    code = await telegram_service.generate_link_code(user.id)
    await telegram_service.link_chat(code.code, chat_id=100500, username=None)

    budget_svc = BudgetService(UnitOfWork(session))
    await budget_svc.upsert_overall(
        user,
        BudgetLimitUpsert(
            amount=Decimal("30000.00"),
            period_type=LimitPeriodType.MONTH,
            rollover=False,
        ),
        None,
    )

    digest = await action_service.get_digest(100500)

    assert digest.overall_remaining == Decimal("30000.00")
    assert digest.remaining_days is not None and digest.remaining_days >= 1
    assert digest.daily_budget is not None and digest.daily_budget > 0
