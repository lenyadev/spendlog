from decimal import Decimal

import pytest

from bot.services.parser import (
    ParseExpenseError,
    match_category_id,
    parse_transaction,
)


@pytest.mark.parametrize(
    ("text", "expected_amount", "expected_type", "expected_comment", "expected_tags"),
    [
        ("Кофе 250", Decimal("250"), "expense", "Кофе", []),
        ("250 Кофе", Decimal("250"), "expense", "Кофе", []),
        ("Утренний латте 250.50", Decimal("250.50"), "expense", "Утренний латте", []),
        ("Такси 450,90 до дома", Decimal("450.90"), "expense", "Такси до дома", []),
        ("Кофе 2в1 120", Decimal("120"), "expense", "Кофе 2в1", []),
        ("500", Decimal("500"), "expense", None, []),
        ("   Обед    350   ", Decimal("350"), "expense", "Обед", []),
        ("+50000 Зарплата", Decimal("50000"), "income", "Зарплата", []),
        ("Аванс +25000,50", Decimal("25000.50"), "income", "Аванс", []),
        (
            "Кофе 250 #утро #Работа",
            Decimal("250"),
            "expense",
            "Кофе",
            ["утро", "работа"],
        ),
        ("#еда Обед 400 #еда", Decimal("400"), "expense", "Обед", ["еда"]),
        (
            "+10000 Фриланс #подработка",
            Decimal("10000"),
            "income",
            "Фриланс",
            ["подработка"],
        ),
    ],
)
def test_parse_transaction_valid(
    text: str,
    expected_amount: Decimal,
    expected_type: str,
    expected_comment: str | None,
    expected_tags: list[str],
):
    result = parse_transaction(text)
    assert result.amount == expected_amount
    assert result.tx_type == expected_type
    assert result.comment == expected_comment
    assert result.tags == expected_tags


@pytest.mark.parametrize(
    "bad_text",
    [
        "",
        "   ",
        "Просто текст без цифр",
        "#только_тег",
        "Кофе 0",
        "Кофе 0.00",
        "+0",
        "Кофе -150",
        "Кофе 12.345",
    ],
)
def test_parse_transaction_invalid(bad_text: str):
    with pytest.raises(ParseExpenseError):
        parse_transaction(bad_text)


def test_match_category_id():
    categories = [
        {"id": 1, "name": "Кофе"},
        {"id": 2, "name": "Такси"},
        {"id": 3, "name": "Продукты"},
    ]

    assert match_category_id("кофе", categories) == 1
    assert match_category_id("ТАКСИ", categories) == 2
    assert match_category_id("Утренний кофе с круассаном", categories) == 1
    assert match_category_id("Кофе и такси", categories) is None
    assert match_category_id("Кинотеатр", categories) is None
    assert match_category_id(None, categories) is None


@pytest.mark.parametrize(
    ("text", "expected_comment", "expected_offset"),
    [
        ("Кофе 250", "Кофе", 0),
        ("вчера такси 450", "такси", -1),
        ("Обед 600 Вчера #работа", "Обед", -1),
        ("вчера 300", None, -1),
    ],
)
def test_parse_transaction_yesterday(
    text: str, expected_comment: str | None, expected_offset: int
):
    result = parse_transaction(text)
    assert result.comment == expected_comment
    assert result.days_offset == expected_offset
