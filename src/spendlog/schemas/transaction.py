from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from spendlog.models.category import CategoryGroup
from spendlog.models.transaction import TransactionType
from spendlog.schemas.tag import TagRead


class TransactionBase(BaseModel):
    type: TransactionType
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    date: AwareDatetime
    category_id: int
    comment: str | None = Field(default=None, max_length=255)

    @field_validator("date")
    @classmethod
    def validate_date_not_future(cls, v: AwareDatetime) -> AwareDatetime:
        now = datetime.now(UTC)
        if v > now + timedelta(minutes=5):
            raise ValueError("Дата операции не может быть в будущем")
        if v.year < 2000:
            raise ValueError("Некорректный год операции")
        return v


class TransactionCreate(TransactionBase):
    tag_ids: list[int] = Field(default_factory=list)


class TransactionUpdate(TransactionBase):
    tag_ids: list[int] | None = None


class TransactionRead(TransactionBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tags: list[TagRead] = Field(default_factory=list)


class TransactionFilters(BaseModel):
    type: TransactionType | None = None
    category_id: int | None = None
    date_from: AwareDatetime | None = None
    date_to: AwareDatetime | None = None
    group: CategoryGroup | None = None
    tag_ids: list[int] | None = None
    search: str | None = None

    @model_validator(mode="after")
    def verify_date(self) -> Self:
        if (self.date_from and self.date_to) and (self.date_from > self.date_to):
            raise ValueError("date_from must not be later than date_to")
        return self


class TransactionPage(BaseModel):
    items: list[TransactionRead]
    total: int
    limit: int
    offset: int
