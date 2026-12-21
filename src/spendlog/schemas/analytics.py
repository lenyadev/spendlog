from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict

from spendlog.models.category import CategoryGroup


class PeriodComparisonBase(BaseModel):
    current_amount: Decimal
    previous_amount: Decimal
    delta_amount: Decimal
    delta_percent: Decimal | None


class CategoryComparisonItem(PeriodComparisonBase):
    category_id: int
    name: str
    group: CategoryGroup | None


class GroupComparisonItem(PeriodComparisonBase):
    group: CategoryGroup


class TopExpenseItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: Decimal
    category_name: str
    description: str | None
    date: datetime


class InsightItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: Literal[
        "group_share_exceeded", "category_spike", "anomaly_expense", "limit_near"
    ]
    severity: Literal["warning", "info"]
    title: str
    message: str


class AnalyticsComparisonResponse(PeriodComparisonBase):
    period_start: datetime
    period_end: datetime
    previous_period_start: datetime
    previous_period_end: datetime
    groups: list[GroupComparisonItem]
    categories: list[CategoryComparisonItem]
    top_expenses: list[TopExpenseItem]
    insights: list[InsightItem]
