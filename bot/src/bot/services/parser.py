import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from bot.texts import (
    ERR_PARSE_EMPTY,
    ERR_PARSE_INVALID_AMOUNT,
    ERR_PARSE_NO_AMOUNT,
    ERR_PARSE_NON_POSITIVE,
)

_TAG_RE = re.compile(r"(?<!\S)#([a-zA-Zа-яА-ЯёЁ0-9_-]{1,32})(?!\S)")
_YESTERDAY_RE = re.compile(r"(?<!\S)вчера(?!\S)", re.IGNORECASE)
_AMOUNT_RE = re.compile(r"(?<!\S)([+-]?\d+(?:[.,]\d{1,2})?)(?!\S)")


class ParseExpenseError(ValueError):
    """Ошибка разбора сообщения."""


@dataclass(frozen=True)
class ParsedTransaction:
    amount: Decimal
    tx_type: str  # "expense" | "income"
    comment: str | None
    tags: list[str] = field(default_factory=list)
    days_offset: int = 0


def parse_transaction(text: str) -> ParsedTransaction:
    cleaned = text.strip()
    if not cleaned:
        raise ParseExpenseError(ERR_PARSE_EMPTY)

    raw_tags = _TAG_RE.findall(cleaned)
    tags = list(dict.fromkeys(t.lower() for t in raw_tags))
    without_tags = _TAG_RE.sub("", cleaned).strip()

    days_offset = 0
    if _YESTERDAY_RE.search(without_tags):
        days_offset = -1
        without_tags = _YESTERDAY_RE.sub("", without_tags).strip()

    matches = list(_AMOUNT_RE.finditer(without_tags))
    if not matches:
        raise ParseExpenseError(ERR_PARSE_NO_AMOUNT)

    match = matches[-1]
    token = match.group(1)
    is_income = token.startswith("+")
    raw_amount = token.lstrip("+").replace(",", ".")

    try:
        amount = Decimal(raw_amount)
    except InvalidOperation as exc:
        raise ParseExpenseError(ERR_PARSE_INVALID_AMOUNT) from exc

    if amount <= 0:
        raise ParseExpenseError(ERR_PARSE_NON_POSITIVE)

    before = without_tags[: match.start()].strip()
    after = without_tags[match.end() :].strip()
    comment = " ".join(part for part in (before, after) if part) or None

    return ParsedTransaction(
        amount=amount,
        tx_type="income" if is_income else "expense",
        comment=comment,
        tags=tags,
        days_offset=days_offset,
    )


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
