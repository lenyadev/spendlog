from datetime import date, datetime
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, Field, model_validator

from spendlog.models.budget_limit import LimitPeriodType


class BudgetLimitUpsert(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    period_type: LimitPeriodType = LimitPeriodType.MONTH
    start_date: date | None = None
    end_date: date | None = None
    rollover: bool = False

    @model_validator(mode="after")
    def verify_budget_limit(self) -> Self:
        if self.period_type == LimitPeriodType.CUSTOM:
            raise ValueError("use POST /budgets/custom instead")

        if self.period_type in (LimitPeriodType.MONTH, LimitPeriodType.WEEK):
            if self.start_date is not None or self.end_date is not None:
                raise ValueError(
                    "start_date and end_date must be omitted for month or week period"
                )
        return self


class BudgetUsageBase(BaseModel):
    limit: Decimal
    spent: Decimal
    carryover: Decimal = Decimal("0.00")
    effective_limit: Decimal  # limit + carryover
    remaining: Decimal
    percent_used: Decimal


class BudgetLimitItem(BudgetUsageBase):
    id: int
    category_id: int | None
    category_name: str | None
    period_type: LimitPeriodType
    start_date: date | None
    end_date: date | None
    rollover: bool
    period_start: datetime
    period_end: datetime
    month: date | None
    daily_budget: Decimal | None = None
    remaining_days: int | None = None


class BudgetsOverview(BaseModel):
    month: str
    overall: BudgetLimitItem | None
    categories: list[BudgetLimitItem]
    flexible: list[BudgetLimitItem] = []


class CustomBudgetLimitCreate(BaseModel):
    category_id: int | None = None
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def verify_custom_budget_limit(self) -> Self:
        if self.start_date > self.end_date:
            raise ValueError("start_date must be less than or equal to end_date")
        return self
