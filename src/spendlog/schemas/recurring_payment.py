from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from spendlog.domain.enums import RecurringFrequency, TransactionType
from spendlog.schemas.tag import TagRead


class RecurringPaymentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    category_id: int
    type: TransactionType
    comment: str | None = Field(default=None, max_length=255)
    frequency: RecurringFrequency
    next_due_date: date
    tag_ids: list[int] = Field(default_factory=list)


class RecurringPaymentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    category_id: int | None = None
    type: TransactionType | None = None
    comment: str | None = Field(default=None, max_length=255)
    frequency: RecurringFrequency | None = None
    next_due_date: date | None = None
    is_active: bool | None = None
    tag_ids: list[int] | None = None


class RecurringPaymentRead(BaseModel):
    id: int
    name: str
    amount: Decimal
    category_id: int
    type: TransactionType
    comment: str | None
    frequency: RecurringFrequency
    next_due_date: date
    is_active: bool
    last_run_at: datetime | None
    created_at: datetime
    tags: list[TagRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
