from datetime import UTC, datetime, timedelta
from decimal import Decimal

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
from spendlog.services.transaction import TransactionService


@pytest.fixture
def telegram_service(session) -> TelegramService:
    return TelegramService(UnitOfWork(session))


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

    # Повторное использование того же кода запрещено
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


async def test_unlinked_chat_forbidden(telegram_service: TelegramService):
    with pytest.raises(ForbiddenError, match="Telegram chat is not linked"):
        await telegram_service.list_categories(chat_id=777777)

    with pytest.raises(ForbiddenError, match="Telegram chat is not linked"):
        await telegram_service.undo_last_transaction(chat_id=777777)


async def test_create_transaction_idempotency(
    telegram_service: TelegramService,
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

    tx1, _ = await telegram_service.create_transaction_with_warning(
        chat_id=100500,
        data=tx_data,
        idempotency_key="tg:100500:42",
    )
    tx2, _ = await telegram_service.create_transaction_with_warning(
        chat_id=100500,
        data=tx_data,
        idempotency_key="tg:100500:42",
    )
    assert tx1.id == tx2.id


async def test_undo_only_bot_transactions(
    telegram_service: TelegramService,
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

    bot_tx1, _ = await telegram_service.create_transaction_with_warning(
        chat_id=100500,
        data=base_data.model_copy(update={"comment": "Bot 1"}),
        idempotency_key="tg:100500:1",
    )
    bot_tx2, _ = await telegram_service.create_transaction_with_warning(
        chat_id=100500,
        data=base_data.model_copy(update={"comment": "Bot 2"}),
        idempotency_key="tg:100500:2",
    )

    undone1 = await telegram_service.undo_last_transaction(100500)
    assert undone1.id == bot_tx2.id

    undone2 = await telegram_service.undo_last_transaction(100500)
    assert undone2.id == bot_tx1.id

    # Веб-операцию бот отменять не должен
    with pytest.raises(NotFoundError, match="No bot transactions to undo"):
        await telegram_service.undo_last_transaction(100500)

    assert await tx_service.get(user.id, web_tx.id) is not None


async def test_weekly_summary_and_ack(
    telegram_service: TelegramService,
    user: User,
    category: Category,
):
    code = await telegram_service.generate_link_code(user.id)
    await telegram_service.link_chat(code.code, chat_id=100500, username=None)

    tx_data = TransactionCreate(
        category_id=category.id,
        amount=Decimal("350.00"),
        date=datetime.now(UTC) - timedelta(hours=2),
        comment="Латте",
        type=TransactionType.EXPENSE,
    )
    await telegram_service.create_transaction_with_warning(
        chat_id=100500, data=tx_data, idempotency_key="tg:100500:10"
    )

    pending = await telegram_service.get_pending_weekly_summaries("2026-W53")
    assert len(pending) == 1
    assert pending[0].chat_id == 100500
    assert pending[0].total_spent == Decimal("350.00")
    assert pending[0].top_categories[0].category_name == "Food"

    await telegram_service.ack_weekly_summary(100500, "2026-W53")

    pending_after = await telegram_service.get_pending_weekly_summaries("2026-W53")
    assert pending_after == []


async def test_create_transaction_resolves_tags_and_budget_warning(
    telegram_service: TelegramService,
    user: User,
    category: Category,
    session,
):
    code = await telegram_service.generate_link_code(user.id)
    await telegram_service.link_chat(code.code, chat_id=100500, username=None)

    # Ставим лимит 1000 ₽ на категорию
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
    tx, warning = await telegram_service.create_transaction_with_warning(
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
    await telegram_service.create_transaction_with_warning(
        chat_id=100500,
        data=tx_data,
        idempotency_key="tg:100500:88",
    )

    suggested = await telegram_service.suggest_category(100500, "  яндекс такси ")
    assert suggested.category_id == category.id
    assert suggested.source == "history"
    assert suggested.confidence is None

    unknown = await telegram_service.suggest_category(100500, "Кинотеатр")
    assert unknown.category_id is None
    assert unknown.source is None
    assert unknown.confidence is None


async def test_get_digest_calculates_daily_budget(
    telegram_service: TelegramService,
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

    digest = await telegram_service.get_digest(100500)
    assert digest.overall_remaining == Decimal("30000.00")
    assert digest.remaining_days is not None and digest.remaining_days >= 1
    assert digest.daily_budget is not None and digest.daily_budget > 0
