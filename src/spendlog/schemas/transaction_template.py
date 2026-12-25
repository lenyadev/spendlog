from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from spendlog.models.transaction import TransactionType
from spendlog.schemas.tag import TagRead


class TemplateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    amount: Decimal | None = None
    category_id: int
    type: TransactionType
    comment: str | None = None
    tag_ids: list[int] = Field(default_factory=list)


class TemplateUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    amount: Decimal | None = None
    category_id: int | None = None
    type: TransactionType | None = None
    comment: str | None = None
    tag_ids: list[int] | None = None


class TemplateRead(BaseModel):
    id: int
    name: str
    amount: Decimal | None
    category_id: int
    type: TransactionType
    comment: str | None
    tags: list[TagRead]

    model_config = ConfigDict(from_attributes=True)
