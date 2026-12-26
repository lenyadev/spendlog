from datetime import date, datetime
from decimal import Decimal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from spendlog.domain.goals import GoalStatus


class GoalCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    target_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    deadline: AwareDatetime | None = None


class GoalUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    target_amount: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    deadline: AwareDatetime | None = None


class GoalRead(BaseModel):
    id: int
    name: str
    target_amount: Decimal
    deadline: datetime | None
    created_at: datetime
    current_amount: Decimal
    progress_percent: Decimal
    average_rate: Decimal | None
    predicted_completion_date: date | None
    status: GoalStatus

    model_config = ConfigDict(from_attributes=True)


class ContributionCreate(BaseModel):
    amount: Decimal = Field(max_digits=12, decimal_places=2)
    date: AwareDatetime
    comment: str | None = Field(default=None, max_length=255)


class ContributionRead(BaseModel):
    id: int
    amount: Decimal
    date: datetime
    comment: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
