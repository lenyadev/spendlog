from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class BudgetLimitUpsert(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class BudgetUsageBase(BaseModel):
    limit: Decimal
    spent: Decimal
    remaining: Decimal
    percent_used: Decimal


class BudgetLimitItem(BudgetUsageBase):
    id: int
    category_id: int | None
    category_name: str | None
    month: date


class BudgetsOverview(BaseModel):
    month: str
    overall: BudgetLimitItem | None
    categories: list[BudgetLimitItem]
