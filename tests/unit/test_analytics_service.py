from datetime import UTC, datetime
from decimal import Decimal

from spendlog.models import Transaction
from spendlog.models.transaction import TransactionType
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.report import ReportFilters
from spendlog.services.analytics import AnalyticsService


async def _seed_transactions(
    session, user, category, amounts, tx_type=TransactionType.EXPENSE
):
    for i, amount in enumerate(amounts, start=1):
        tx = Transaction(
            user_id=user.id,
            type=tx_type,
            amount=Decimal(amount),
            date=datetime(2026, 11, i, 12, tzinfo=UTC),
            category_id=category.id,
        )
        TransactionRepository(session).add(tx)
    await session.flush()


async def test_get_comparison_returns_data(
    analytics_service: AnalyticsService, user, category, session
):
    await _seed_transactions(session, user, category, ["100.00", "200.00"])
    response = await analytics_service.get_comparison(user)
    assert response.current_amount >= Decimal("0")
    assert len(response.categories) >= 1
    assert isinstance(response.top_expenses, list)
    assert isinstance(response.insights, list)


async def test_get_categories_report(
    analytics_service: AnalyticsService, user, category, session
):
    await _seed_transactions(session, user, category, ["100.00", "200.00"])
    report = await analytics_service.get_categories_report(
        user,
        ReportFilters(
            date_from=datetime(2026, 11, 1).date(),
            date_to=datetime(2026, 11, 30).date(),
        ),
    )
    assert report.total == Decimal("300.00")
    assert len(report.items) == 1


async def test_get_allocation_report(
    analytics_service: AnalyticsService, user, category, session
):
    await _seed_transactions(session, user, category, ["100.00"])
    report = await analytics_service.get_allocation_report(user, "2026-11")
    assert report.month == "2026-11"
    assert len(report.groups) == 3
