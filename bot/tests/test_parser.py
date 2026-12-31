from datetime import date
from decimal import Decimal

import pytest

from bot.services.parser import (
    ParseExpenseError,
    match_category_id,
    parse_amount_reply,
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
    ("text", "expected_comment", "expected_date"),
    [
        ("Кофе 250", "Кофе", None),
        ("вчера такси 450", "такси", date(2026, 12, 29)),
        ("Обед 600 Вчера #работа", "Обед", date(2026, 12, 29)),
        ("вчера 300", None, date(2026, 12, 29)),
    ],
)
def test_parse_transaction_yesterday(
    text: str, expected_comment: str | None, expected_date: date | None
):
    result = parse_transaction(text, today=date(2026, 12, 30))
    assert result.comment == expected_comment
    assert result.tx_date == expected_date


def test_parse_transaction_leading_words():
    ref = date(2026, 12, 30)

    yesterday = parse_transaction("вчера кофе 250", today=ref)
    assert yesterday.tx_date == date(2026, 12, 29)
    assert yesterday.amount == Decimal("250")
    assert yesterday.comment == "кофе"

    day_before = parse_transaction("Позавчера такси 450.50 #работа", today=ref)
    assert day_before.tx_date == date(2026, 12, 28)
    assert day_before.amount == Decimal("450.50")
    assert day_before.comment == "такси"
    assert day_before.tags == ["работа"]


def test_parse_transaction_leading_dd_mm_and_full_date():
    ref = date(2026, 12, 30)

    short = parse_transaction("28.12 кофе 250", today=ref)
    assert short.tx_date == date(2026, 12, 28)
    assert short.amount == Decimal("250")
    assert short.comment == "кофе"

    full = parse_transaction("28.12.2026 подписка 500", today=ref)
    assert full.tx_date == date(2026, 12, 28)
    assert full.amount == Decimal("500")
    assert full.comment == "подписка"


def test_parse_transaction_december_in_january_uses_previous_year():
    january_ref = date(2027, 1, 10)
    parsed = parse_transaction("28.12 подарок 3000", today=january_ref)
    assert parsed.tx_date == date(2026, 12, 28)


@pytest.mark.parametrize(
    "raw",
    [
        "31.02 кофе 250",
        "05.01.2027 кофе 250",
        "15.05.1999 кофе 250",
    ],
)
def test_parse_transaction_invalid_or_future_date_raises(raw: str):
    with pytest.raises(ParseExpenseError):
        parse_transaction(raw, today=date(2026, 12, 30))


def test_parse_amount_reply_valid_and_invalid():
    assert parse_amount_reply("350") == Decimal("350")
    assert parse_amount_reply("1250,50") == Decimal("1250.50")

    for bad in ("", "0", "-100", "+200", "кофе 350", "много"):
        with pytest.raises(ParseExpenseError):
            parse_amount_reply(bad)
