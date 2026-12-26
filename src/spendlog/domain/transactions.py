from dataclasses import dataclass
from datetime import datetime

from spendlog.models.category import CategoryGroup
from spendlog.models.transaction import TransactionType


@dataclass(frozen=True)
class TransactionFilter:
    type: TransactionType | None = None
    category_id: int | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    group: CategoryGroup | None = None
    tag_ids: list[int] | None = None
    search: str | None = None
