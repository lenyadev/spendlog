from datetime import date
from decimal import Decimal

MONTHS_NOM = {
    1: "январь",
    2: "февраль",
    3: "март",
    4: "апрель",
    5: "май",
    6: "июнь",
    7: "июль",
    8: "август",
    9: "сентябрь",
    10: "октябрь",
    11: "ноябрь",
    12: "декабрь",
}

MONTHS_GEN = {
    1: "янв",
    2: "фев",
    3: "мар",
    4: "апр",
    5: "май",
    6: "июн",
    7: "июл",
    8: "авг",
    9: "сен",
    10: "окт",
    11: "ноя",
    12: "дек",
}


def format_money(value: str | Decimal | float | int) -> str:
    amount = Decimal(str(value))
    if amount == amount.to_integral_value():
        formatted = f"{int(amount):,}".replace(",", " ")
    else:
        formatted = f"{amount:,.2f}".replace(",", " ")
    return f"{formatted} ₽"


def format_month_ru(ym: str) -> str:
    try:
        year, month = ym.split("-")
        return f"{MONTHS_NOM[int(month)]} {year}"
    except ValueError, KeyError:
        return ym


def format_period_ru(date_from: date, date_to: date) -> str:
    m1 = MONTHS_GEN[date_from.month]
    m2 = MONTHS_GEN[date_to.month]
    if date_from.year == date_to.year:
        return f"{date_from.day} {m1} — {date_to.day} {m2} {date_to.year}"
    return f"{date_from.day} {m1} {date_from.year} — {date_to.day} {m2} {date_to.year}"
