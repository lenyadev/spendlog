import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

from bot.texts import (
    ERR_PARSE_EMPTY,
    ERR_PARSE_INVALID_AMOUNT,
    ERR_PARSE_NO_AMOUNT,
    ERR_PARSE_NON_POSITIVE,
)

_TAG_RE = re.compile(r"(?<!\S)#([a-zA-Zа-яА-ЯёЁ0-9_-]{1,32})(?!\S)")
_AMOUNT_RE = re.compile(r"(?<!\S)([+-]?\d+(?:[.,]\d{1,2})?)(?!\S)")
_YESTERDAY_WORD_RE = re.compile(r"(?<!\S)вчера(?!\S)", re.IGNORECASE)

# Префикс даты строго в начале сообщения (после удаления тегов)
_DATE_PREFIX_RE = re.compile(
    r"^(?:(позавчера|вчера)|(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?)(?=\s|$)",
    re.IGNORECASE,
)


class ParseExpenseError(ValueError):
    """Ошибка разбора сообщения."""


@dataclass(frozen=True)
class ParsedTransaction:
    amount: Decimal
    tx_type: str  # "expense" | "income"
    comment: str | None
    tags: list[str] = field(default_factory=list)
    tx_date: date | None = None


def _extract_leading_date(text: str, today: date) -> tuple[date | None, str]:
    match = _DATE_PREFIX_RE.match(text)
    if not match:
        return None, text

    rest = text[match.end() :].strip()
    word, day_str, month_str, year_str = match.groups()

    if word:
        offset = -2 if word.lower() == "позавчера" else -1
        return today + timedelta(days=offset), rest

    day, month = int(day_str), int(month_str)
    if year_str:
        year = int(year_str)
        try:
            parsed = date(year, month, day)
        except ValueError as exc:
            raise ParseExpenseError(
                "Некорректная дата. Проверьте число и месяц."
            ) from exc
    else:
        # Для формата ДД.ММ без года: сначала пробуем текущий год.
        # Если дата ещё не наступила (например, 28.12 в январе) — берём прошлый год.
        try:
            candidate = date(today.year, month, day)
        except ValueError as exc:
            # Обработка 29.02, если прошлый год был високосным, а текущий — нет
            if month == 2 and day == 29:
                try:
                    candidate = date(today.year - 1, 2, 29)
                except ValueError as inner_exc:
                    raise ParseExpenseError(
                        "Некорректная дата. Проверьте число и месяц."
                    ) from inner_exc
            else:
                raise ParseExpenseError(
                    "Некорректная дата. Проверьте число и месяц."
                ) from exc

        if candidate > today:
            try:
                parsed = date(today.year - 1, month, day)
            except ValueError as exc:
                raise ParseExpenseError(
                    "Некорректная дата. Проверьте число и месяц."
                ) from exc
        else:
            parsed = candidate

    if parsed > today:
        raise ParseExpenseError("Нельзя записать операцию будущим числом.")
    if parsed.year < 2000:
        raise ParseExpenseError("Слишком старая дата операции.")

    return parsed, rest


def _parse_amount_token(token: str) -> tuple[Decimal, str]:
    if token.startswith("-"):
        raise ParseExpenseError(ERR_PARSE_NON_POSITIVE)

    is_income = token.startswith("+")
    raw_amount = token.lstrip("+").replace(",", ".")

    try:
        amount = Decimal(raw_amount)
    except InvalidOperation as exc:
        raise ParseExpenseError(ERR_PARSE_INVALID_AMOUNT) from exc

    if amount <= 0:
        raise ParseExpenseError(ERR_PARSE_NON_POSITIVE)

    return amount, ("income" if is_income else "expense")


def parse_transaction(text: str, today: date | None = None) -> ParsedTransaction:
    cleaned = text.strip()
    if not cleaned:
        raise ParseExpenseError(ERR_PARSE_EMPTY)

    if isinstance(today, datetime):
        ref_today = today.date()
    else:
        ref_today = today or date.today()

    raw_tags = _TAG_RE.findall(cleaned)
    tags = list(dict.fromkeys(t.lower() for t in raw_tags))
    without_tags = _TAG_RE.sub("", cleaned).strip()

    tx_date, without_date = _extract_leading_date(without_tags, ref_today)
    if tx_date is None and _YESTERDAY_WORD_RE.search(without_date):
        tx_date = ref_today - timedelta(days=1)
        without_date = _YESTERDAY_WORD_RE.sub("", without_date).strip()

    matches = list(_AMOUNT_RE.finditer(without_date))
    if not matches:
        raise ParseExpenseError(ERR_PARSE_NO_AMOUNT)

    match = matches[-1]
    amount, tx_type = _parse_amount_token(match.group(1))

    before = without_date[: match.start()].strip()
    after = without_date[match.end() :].strip()
    comment = " ".join(part for part in (before, after) if part) or None

    return ParsedTransaction(
        amount=amount,
        tx_type=tx_type,
        comment=comment,
        tags=tags,
        tx_date=tx_date,
    )


def parse_amount_reply(text: str) -> Decimal:
    """Разбирает ответ (reply) на сообщение бота для исправления суммы."""
    cleaned = text.strip()
    if not cleaned:
        raise ParseExpenseError(ERR_PARSE_EMPTY)

    match = _AMOUNT_RE.fullmatch(cleaned)
    if not match:
        raise ParseExpenseError("Укажите только новую сумму, например: 350 или 1250.50")

    token = match.group(1)
    if token.startswith(("-", "+")):
        raise ParseExpenseError("Укажите положительную сумму без знака, например: 350")

    amount, _ = _parse_amount_token(token)
    return amount


def match_category_id(comment: str | None, categories: list[dict]) -> int | None:
    if not comment:
        return None

    text_lower = comment.lower()
    words = set(re.findall(r"\w+", text_lower))

    for category in categories:
        if category["name"].strip().lower() == text_lower:
            return category["id"]

    matched_ids = [
        category["id"]
        for category in categories
        if category["name"].strip().lower() in words
    ]
    if len(matched_ids) == 1:
        return matched_ids[0]

    return None
