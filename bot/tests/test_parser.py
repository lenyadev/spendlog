from decimal import Decimal

import pytest

from bot.services.parser import (
    ParseExpenseError,
    match_category_id,
    parse_expense,
)


@pytest.mark.parametrize(
    ("text", "expected_amount", "expected_comment"),
    [
        ("Кофе 250", Decimal("250"), "Кофе"),
        ("250 Кофе", Decimal("250"), "Кофе"),
        ("Утренний латте 250.50", Decimal("250.50"), "Утренний латте"),
        ("Такси 450,90 до дома", Decimal("450.90"), "Такси до дома"),
        ("Кофе 2в1 120", Decimal("120"), "Кофе 2в1"),
        ("500", Decimal("500"), None),
        ("   Обед    350   ", Decimal("350"), "Обед"),
    ],
)
def test_parse_expense_valid(
    text: str, expected_amount: Decimal, expected_comment: str | None
):
    result = parse_expense(text)
    assert result.amount == expected_amount
    assert result.comment == expected_comment


@pytest.mark.parametrize(
    "bad_text",
    [
        "",
        "   ",
        "Просто текст без цифр",
        "Кофе 0",
        "Кофе 0.00",
        "Кофе -150",
        "Кофе 12.345",  # больше 2 знаков после запятой
    ],
)
def test_parse_expense_invalid(bad_text: str):
    with pytest.raises(ParseExpenseError):
        parse_expense(bad_text)


def test_match_category_id():
    categories = [
        {"id": 1, "name": "Кофе"},
        {"id": 2, "name": "Такси"},
        {"id": 3, "name": "Продукты"},
    ]

    # Точное совпадение (регистронезависимо)
    assert match_category_id("кофе", categories) == 1
    assert match_category_id("ТАКСИ", categories) == 2

    # Вхождение слова в описание
    assert match_category_id("Утренний кофе с круассаном", categories) == 1

    # Неоднозначность (два совпадения сразу -> бот должен спросить кнопками)
    assert match_category_id("Кофе и такси", categories) is None

    # Нет совпадений или пустой комментарий
    assert match_category_id("Кинотеатр", categories) is None
    assert match_category_id(None, categories) is None
