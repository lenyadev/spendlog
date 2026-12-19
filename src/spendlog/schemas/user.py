from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class UserSettingsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    needs_percent: int
    wants_percent: int
    future_percent: int
    period_start_day: int


class UserSettingsUpdate(BaseModel):
    needs_percent: int = Field(ge=0, le=100)
    wants_percent: int = Field(ge=0, le=100)
    future_percent: int = Field(ge=0, le=100)
    period_start_day: int = Field(ge=1, le=28)

    @model_validator(mode="after")
    def validate_ratios(self) -> Self:
        if self.needs_percent + self.wants_percent + self.future_percent != 100:
            raise ValueError("Percents must add up to 100")
        return self
