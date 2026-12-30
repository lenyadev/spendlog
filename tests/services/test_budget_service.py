from datetime import UTC, datetime
from decimal import Decimal

import pytest

from spendlog.domain.exceptions import NotFoundError
from spendlog.models import Category, Transaction
from spendlog.models.budget_limit import LimitPeriodType
from spendlog.models.transaction import TransactionType
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.budget import BudgetLimitUpsert
from spendlog.services.budget import BudgetService


async def test_upsert_overall_creates_limit(budget_service: BudgetService, user):
    data = BudgetLimitUpsert(
        amount=Decimal("50000.00"),
        period_type=LimitPeriodType.MONTH,
        rollover=False,
    )
    item = await budget_service.upsert_overall(user, data, "2026-11")
    assert item.limit == Decimal("50000.00")
    assert item.spent == Decimal("0")
    assert item.remaining == Decimal("50000.00")


async def test_upsert_category_limit(budget_service: BudgetService, user, category):
    data = BudgetLimitUpsert(
        amount=Decimal("10000.00"),
        period_type=LimitPeriodType.MONTH,
        rollover=False,
    )
    item = await budget_service.upsert_category(user, category.id, data, "2026-11")
    assert item.category_id == category.id
    assert item.category_name == category.name


async def test_upsert_category_foreign_raises(
    budget_service: BudgetService, user, other_category
):
    data = BudgetLimitUpsert(
        amount=Decimal("10000.00"),
        period_type=LimitPeriodType.MONTH,
        rollover=False,
    )
    with pytest.raises(NotFoundError, match="Category not found"):
        await budget_service.upsert_category(user, other_category.id, data, "2026-11")


async def test_delete_overall_nonexistent_raises(budget_service: BudgetService, user):
    with pytest.raises(NotFoundError, match="Budget limit not found"):
        await budget_service.delete_overall(user, "2026-11", LimitPeriodType.MONTH)


async def test_get_overview_returns_limits(
    budget_service: BudgetService, user, session
):
    # категория + транзакция + лимит
    cat = Category(user_id=user.id, name="Food")
    CategoryRepository(session).add(cat)
    await session.flush()

    tx = Transaction(
        user_id=user.id,
        type=TransactionType.EXPENSE,
        amount=Decimal("500.00"),
        date=datetime(2026, 11, 5, 12, tzinfo=UTC),
        category_id=cat.id,
    )
    TransactionRepository(session).add(tx)
    await session.flush()

    data = BudgetLimitUpsert(
        amount=Decimal("10000.00"),
        period_type=LimitPeriodType.MONTH,
        rollover=False,
    )
    await budget_service.upsert_category(user, cat.id, data, "2026-11")

    overview = await budget_service.get_overview(user, "2026-11")
    assert overview.month == "2026-11"
    assert len(overview.categories) == 1
    assert overview.categories[0].spent == Decimal("500.00")
    assert overview.categories[0].remaining == Decimal("9500.00")
