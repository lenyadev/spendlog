from fastapi import APIRouter

from spendlog.core.dependencies import CategoryServiceDep, CurrentUserDep
from spendlog.models import Category
from spendlog.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryRead])
async def list_categories(
    service: CategoryServiceDep, user: CurrentUserDep
) -> list[Category]:
    return await service.list(user.id)


@router.get("/{category_id}", response_model=CategoryRead)
async def get_category(
    category_id: int, service: CategoryServiceDep, user: CurrentUserDep
) -> Category:
    return await service.get(user.id, category_id)


@router.post("", response_model=CategoryRead, status_code=201)
async def create_category(
    data: CategoryCreate, service: CategoryServiceDep, user: CurrentUserDep
) -> Category:
    return await service.create(user.id, data)


@router.put("/{category_id}", response_model=CategoryRead)
async def update_category(
    category_id: int,
    data: CategoryUpdate,
    service: CategoryServiceDep,
    user: CurrentUserDep,
) -> Category:
    return await service.update(user.id, category_id, data)


@router.delete("/{category_id}", status_code=204)
async def delete_category(
    category_id: int, service: CategoryServiceDep, user: CurrentUserDep
) -> None:
    await service.delete(user.id, category_id)
