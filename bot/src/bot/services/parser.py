import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

# Ищет число (целое или с точкой/запятой), окруженное границами слов/пробелами
_AMOUNT_RE = re.compile(r"(?<!\S)(-?\d+(?:[.,]\d{1,2})?)(?!\S)")


class ParseExpenseError(ValueError):
    """Ошибка разбора сообщения расхода."""


@dataclass(frozen=True)
class ParsedExpense:
    amount: Decimal
    comment: str | None


def parse_expense(text: str) -> ParsedExpense:
    cleaned = text.strip()
    if not cleaned:
        raise ParseExpenseError("Пустое сообщение.")

    matches = list(_AMOUNT_RE.finditer(cleaned))
    if not matches:
        raise ParseExpenseError(
            "Не нашёл сумму. Напишите, например: <code>Кофе 250</code>"
        )

    # Берем последнее число в строке (удобно для «Кофе 2в1 250» или «Кофе 250»)
    match = matches[-1]
    raw_amount = match.group(1).replace(",", ".")
    try:
        amount = Decimal(raw_amount)
    except InvalidOperation as exc:
        raise ParseExpenseError("Некорректная сумма.") from exc

    if amount <= 0:
        raise ParseExpenseError("Сумма должна быть больше нуля.")

    # Вырезаем сумму из текста и чистим пробелы -> получаем описание
    before = cleaned[: match.start()].strip()
    after = cleaned[match.end() :].strip()
    comment = " ".join(part for part in (before, after) if part) or None

    return ParsedExpense(amount=amount, comment=comment)


def match_category_id(comment: str | None, categories: list[dict]) -> int | None:
    if not comment:
        return None

    text_lower = comment.lower()
    words = set(re.findall(r"\w+", text_lower))

    # 1. Точное совпадение с названием категории ("кофе" == "Кофе")
    for category in categories:
        if category["name"].strip().lower() == text_lower:
            return category["id"]

    # 2. Название категории совпадает
    # с одним из слов описания («утренний кофе» -> «Кофе»)
    matched_ids = [
        category["id"]
        for category in categories
        if category["name"].strip().lower() in words
    ]
    if len(matched_ids) == 1:
        return matched_ids[0]

    return None
