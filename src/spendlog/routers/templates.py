from fastapi import APIRouter, status

from spendlog.core.dependencies import CurrentUserDep, TemplateServiceDep
from spendlog.models import TransactionTemplate
from spendlog.schemas.transaction_template import (
    TemplateCreate,
    TemplateRead,
    TemplateUpdate,
)

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("", response_model=list[TemplateRead])
async def list_templates(
    service: TemplateServiceDep, user: CurrentUserDep
) -> list[TransactionTemplate]:
    return await service.list(user.id)


@router.get("/{template_id}", response_model=TemplateRead)
async def get_template(
    template_id: int,
    service: TemplateServiceDep,
    user: CurrentUserDep,
) -> TransactionTemplate:
    return await service.get(user.id, template_id)


@router.post("", response_model=TemplateRead, status_code=status.HTTP_201_CREATED)
async def create_template(
    data: TemplateCreate,
    service: TemplateServiceDep,
    user: CurrentUserDep,
) -> TransactionTemplate:
    return await service.create(user.id, data)


@router.put("/{template_id}", response_model=TemplateRead)
async def update_template(
    template_id: int,
    data: TemplateUpdate,
    service: TemplateServiceDep,
    user: CurrentUserDep,
) -> TransactionTemplate:
    return await service.update(user.id, template_id, data)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(
    template_id: int,
    service: TemplateServiceDep,
    user: CurrentUserDep,
) -> None:
    await service.delete(user.id, template_id)
