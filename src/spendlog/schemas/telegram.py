from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from spendlog.domain.enums import TransactionType
from spendlog.schemas.analytics import InsightItem
from spendlog.schemas.report import AllocationReportResponse
from spendlog.schemas.transaction import TransactionRead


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
    tags: list[str] = Field(default_factory=list, max_length=10)


class BotGoalContributionCreate(BaseModel):
    chat_id: int
    amount: Decimal = Field(gt=0)
    date: datetime
    comment: str | None = Field(default=None, max_length=255)


class BotTransactionResponse(TransactionRead):
    budget_warning: str | None = None


class BotDigestResponse(BaseModel):
    income_total: Decimal
    expense_total: Decimal
    balance: Decimal
    daily_budget: Decimal | None
    remaining_days: int | None
    overall_remaining: Decimal | None
    allocation: AllocationReportResponse
    insights: list[InsightItem]


class BotSettingsResponse(BaseModel):
    timezone: str


class BotTransactionAmountUpdate(BaseModel):
    chat_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class BotTransactionSearchResponse(BaseModel):
    query: str
    items: list[TransactionRead]
    total_count: int
    expense_total: Decimal
    income_total: Decimal


class BotTemplateFromTransactionCreate(BaseModel):
    chat_id: int
    transaction_id: int
    name: str | None = Field(default=None, max_length=100)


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
