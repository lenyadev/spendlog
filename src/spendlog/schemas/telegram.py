from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from spendlog.domain.enums import TransactionType


class LinkCodeResponse(BaseModel):
    code: str
    expires_at: datetime


class TelegramStatusResponse(BaseModel):
    linked: bool
    username: str | None = None


class BotLinkRequest(BaseModel):
    code: str = Field(min_length=4, max_length=16)
    chat_id: int
    username: str | None = None


class BotTransactionCreate(BaseModel):
    chat_id: int
    idempotency_key: str = Field(min_length=1, max_length=128)
    category_id: int
    amount: Decimal = Field(gt=0)
    date: datetime
    comment: str | None = Field(default=None, max_length=255)
    type: TransactionType = TransactionType.EXPENSE


class WeeklyCategoryBreakdown(BaseModel):
    category_name: str
    amount: Decimal


class WeeklySummaryItem(BaseModel):
    chat_id: int
    total_spent: Decimal
    top_categories: list[WeeklyCategoryBreakdown]


class WeeklySummaryAckRequest(BaseModel):
    chat_id: int
    week_key: str = Field(min_length=1, max_length=16)
