from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from spendlog.models.category import CategoryGroup, CategoryIcon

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
