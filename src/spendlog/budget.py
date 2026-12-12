from datetime import UTC, date, datetime, time
from decimal import Decimal
from zoneinfo import ZoneInfo

from spendlog.settings import get_settings


def month_bounds(
    month: str | None = None, tz: ZoneInfo | None = None
) -> tuple[datetime, datetime]:
    tz = tz or get_settings().default_timezone
    if month is not None:
        year, month_num = map(int, month.split("-"))
    else:
        now = datetime.now(tz)
        year = now.year
        month_num = now.month

    first = date(year, month_num, 1)
    if month_num == 12:
        next_first = date(year + 1, 1, 1)
    else:
        next_first = date(year, month_num + 1, 1)

    start = datetime.combine(first, time.min, tzinfo=tz).astimezone(UTC)
    end = datetime.combine(next_first, time.min, tzinfo=tz).astimezone(UTC)
    return start, end


def calc_usage(
    limit: Decimal | None, spent: Decimal
) -> tuple[Decimal | None, Decimal | None]:
    if limit is None:
        return None, None

    remaining = limit - spent
    percent_used = ((spent / limit) * 100).quantize(Decimal("0.01"))
    return remaining, percent_used
