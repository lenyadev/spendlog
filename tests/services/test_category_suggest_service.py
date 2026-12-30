from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.core.uow import UnitOfWork
from spendlog.domain.enums import TransactionType
from spendlog.models import Category, Transaction, User
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.ml_model import MlModelRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.services.category_suggest import CategorySuggestService
from spendlog.services.ml_training import MlTrainingService


@pytest.mark.asyncio
async def test_suggest_chain_exact_ml_history_none(
    session: AsyncSession, uow: UnitOfWork, user: User, category: Category
) -> None:
    cat_repo = CategoryRepository(session)
    tx_repo = TransactionRepository(session)

    taxi = Category(user_id=user.id, name="Такси")
    cafe = Category(user_id=user.id, name="Кафе")
    cat_repo.add(taxi)
    cat_repo.add(cafe)
    await session.flush()

    dt_morning = datetime(2026, 12, 10, 9, 30, tzinfo=UTC)
    dt_evening = datetime(2026, 12, 11, 21, 0, tzinfo=UTC)

    samples = [
        *[
            ("ВкусВилл продукты", Decimal("1400.00"), dt_evening, category.id)
            for _ in range(10)
        ],
        *[
            ("Яндекс Го поездка", Decimal("450.00"), dt_morning, taxi.id)
            for _ in range(10)
        ],
        *[
            ("Кофемания завтрак", Decimal("650.00"), dt_morning, cafe.id)
            for _ in range(10)
        ],
    ]
    for comment, amount, dt, cat_id in samples:
        tx_repo.add(
            Transaction(
                user_id=user.id,
                category_id=cat_id,
                type=TransactionType.EXPENSE,
                amount=amount,
                date=dt,
                comment=comment,
            )
        )
    await session.flush()

    suggest_service = CategorySuggestService(uow)

    # 1. Точное совпадение по имени категории (работает даже до обучения ML)
    exact = await suggest_service.suggest(user.id, "такси")
    assert exact.category_id == taxi.id
    assert exact.source == "exact"
    assert exact.confidence is None

    # 2. Обучаем персональную ML-модель
    trained = await MlTrainingService(uow).train_for_user(user.id)
    assert trained is True

    # 3. Опечатка -> срабатывает ML
    ml_res = await suggest_service.suggest(
        user.id, "вкусвил", amount=Decimal("1200.00"), occurred_at=dt_evening
    )
    assert ml_res.category_id == category.id
    assert ml_res.source == "ml"
    assert ml_res.confidence is not None and ml_res.confidence >= 0.65

    # 4. Неизвестный запрос -> None
    unknown = await suggest_service.suggest(user.id, "zzz999 qqqxxx")
    assert unknown.category_id is None
    assert unknown.source is None
    assert unknown.confidence is None


@pytest.mark.asyncio
async def test_suggest_recovers_from_corrupted_model(
    session: AsyncSession, uow: UnitOfWork, user: User, category: Category
) -> None:
    dt = datetime(2026, 12, 12, 18, 0, tzinfo=UTC)
    TransactionRepository(session).add(
        Transaction(
            user_id=user.id,
            category_id=category.id,
            type=TransactionType.EXPENSE,
            amount=Decimal("500.00"),
            date=dt,
            comment="Редкий магазин",
        )
    )
    await session.flush()

    ml_repo = MlModelRepository(session)
    await ml_repo.upsert_model(user.id, b"broken-blob", samples_count=30, trained_at=dt)

    res = await CategorySuggestService(uow).suggest(user.id, "Редкий магазин")
    assert res.category_id == category.id
    assert res.source == "history"
    assert await ml_repo.get_by_user_id(user.id) is None
