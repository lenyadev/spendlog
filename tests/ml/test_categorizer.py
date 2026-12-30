from datetime import UTC, datetime
from decimal import Decimal

import pytest

from spendlog.ml.categorizer import (
    CONFIDENCE_THRESHOLD,
    MIN_SAMPLES,
    CorruptedModelError,
    TrainingSample,
    predict_category,
    train_model,
)

FOOD_ID = 1
TAXI_ID = 2
CAFE_ID = 3


def _make_dataset() -> list[TrainingSample]:
    dt_morning = datetime(2026, 12, 10, 9, 30, tzinfo=UTC)
    dt_evening = datetime(2026, 12, 11, 21, 15, tzinfo=UTC)

    food = [
        TrainingSample("ВкусВилл продукты", Decimal("1450.00"), dt_evening, FOOD_ID),
        TrainingSample("Пятёрочка у дома", Decimal("890.00"), dt_evening, FOOD_ID),
        TrainingSample(
            "Перекрёсток супермаркет", Decimal("2300.00"), dt_evening, FOOD_ID
        ),
        TrainingSample("ВкусВилл молоко хлеб", Decimal("620.00"), dt_morning, FOOD_ID),
        TrainingSample("Магнит продукты", Decimal("1100.00"), dt_evening, FOOD_ID),
        TrainingSample("ВкусВилл доставка", Decimal("1850.00"), dt_evening, FOOD_ID),
        TrainingSample("Пятёрочка овощи", Decimal("540.00"), dt_evening, FOOD_ID),
        TrainingSample("Ашан гипермаркет", Decimal("4200.00"), dt_evening, FOOD_ID),
        TrainingSample("Самокат продукты", Decimal("980.00"), dt_evening, FOOD_ID),
        TrainingSample("ВкусВилл сыр", Decimal("760.00"), dt_evening, FOOD_ID),
    ]
    taxi = [
        TrainingSample("Яндекс Такси", Decimal("450.00"), dt_morning, TAXI_ID),
        TrainingSample("Яндекс Го поездка", Decimal("520.00"), dt_evening, TAXI_ID),
        TrainingSample("Такси до вокзала", Decimal("680.00"), dt_morning, TAXI_ID),
        TrainingSample("Яндекс Такси домой", Decimal("490.00"), dt_evening, TAXI_ID),
        TrainingSample("Uber поездка", Decimal("550.00"), dt_evening, TAXI_ID),
        TrainingSample("Яндекс Го комфорт", Decimal("790.00"), dt_morning, TAXI_ID),
        TrainingSample("Такси в аэропорт", Decimal("1400.00"), dt_morning, TAXI_ID),
        TrainingSample("Яндекс Такси", Decimal("410.00"), dt_evening, TAXI_ID),
        TrainingSample("Яндекс Го", Decimal("380.00"), dt_morning, TAXI_ID),
        TrainingSample("Такси", Decimal("350.00"), dt_evening, TAXI_ID),
    ]
    cafe = [
        TrainingSample("Кофемания завтрак", Decimal("950.00"), dt_morning, CAFE_ID),
        TrainingSample("Шоколадница кофе", Decimal("420.00"), dt_morning, CAFE_ID),
        TrainingSample("Surf Coffee капучино", Decimal("320.00"), dt_morning, CAFE_ID),
        TrainingSample("Кофейня у офиса", Decimal("290.00"), dt_morning, CAFE_ID),
        TrainingSample("Старбакс латте", Decimal("450.00"), dt_morning, CAFE_ID),
        TrainingSample("Кафе обед", Decimal("780.00"), dt_morning, CAFE_ID),
        TrainingSample("Булочная кофе", Decimal("340.00"), dt_morning, CAFE_ID),
        TrainingSample("Даблби раф", Decimal("390.00"), dt_morning, CAFE_ID),
        TrainingSample("Прайм ланч", Decimal("650.00"), dt_morning, CAFE_ID),
        TrainingSample("Кофе с собой", Decimal("260.00"), dt_morning, CAFE_ID),
    ]
    return food + taxi + cafe


def test_train_returns_none_when_too_few_samples() -> None:
    dataset = _make_dataset()[: MIN_SAMPLES - 1]
    dataset.append(TrainingSample("   ", Decimal("100.00"), datetime.now(UTC), FOOD_ID))
    assert train_model(dataset) is None


def test_train_returns_none_when_single_class() -> None:
    dt = datetime.now(UTC)
    samples = [
        TrainingSample(f"ВкусВилл покупка {i}", Decimal("500.00"), dt, FOOD_ID)
        for i in range(MIN_SAMPLES + 5)
    ]
    assert train_model(samples) is None


def test_predict_handles_typos_and_morphology() -> None:
    blob = train_model(_make_dataset())
    assert blob is not None

    dt = datetime(2026, 12, 20, 19, 0, tzinfo=UTC)

    pred_food = predict_category(blob, "вкусвил", Decimal("1200.00"), dt)
    assert pred_food is not None
    assert pred_food.category_id == FOOD_ID
    assert pred_food.confidence >= CONFIDENCE_THRESHOLD

    dt_morning = datetime(2026, 12, 20, 9, 30, tzinfo=UTC)
    pred_taxi = predict_category(blob, "яндекс.го", Decimal("470.00"), dt_morning)
    assert pred_taxi is not None
    assert pred_taxi.category_id == TAXI_ID
    assert pred_taxi.confidence >= CONFIDENCE_THRESHOLD


def test_predict_respects_confidence_threshold() -> None:
    blob = train_model(_make_dataset())
    assert blob is not None

    dt = datetime(2026, 12, 20, 15, 0, tzinfo=UTC)
    pred = predict_category(
        blob,
        "zzz999 qqqxxx",
        Decimal("10000.00"),
        dt,
        threshold=0.80,
    )
    assert pred is None


def test_predict_filters_by_allowed_categories() -> None:
    blob = train_model(_make_dataset())
    assert blob is not None

    dt = datetime(2026, 12, 20, 19, 0, tzinfo=UTC)
    pred = predict_category(
        blob,
        "ВкусВилл",
        Decimal("1500.00"),
        dt,
        allowed_category_ids={TAXI_ID, CAFE_ID},
    )
    assert pred is None


def test_predict_raises_on_corrupted_blob() -> None:
    with pytest.raises(CorruptedModelError):
        predict_category(
            b"corrupted-binary-payload",
            "ВкусВилл",
            Decimal("500.00"),
            datetime.now(UTC),
        )
