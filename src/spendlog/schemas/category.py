from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

from spendlog.domain.enums import CategoryGroup, CategoryIcon

CategoryName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class CategoryCreate(BaseModel):
    name: CategoryName
    group: CategoryGroup | None = None
    icon: CategoryIcon | None = None


class CategoryUpdate(BaseModel):
    name: CategoryName
    group: CategoryGroup | None = None
    icon: CategoryIcon | None = None


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    group: CategoryGroup | None = None
    icon: CategoryIcon | None = None


SuggestSource = Literal["exact", "ml", "history"]


class CategorySuggestResponse(BaseModel):
    category_id: int | None = None
    source: SuggestSource | None = None
    confidence: float | None = None
