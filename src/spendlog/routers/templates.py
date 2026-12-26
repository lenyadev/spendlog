from fastapi import APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.core.dependencies import CurrentUserDep, SessionDep
from spendlog.crud import category as category_crud
from spendlog.crud import transaction_templates as templates_crud
from spendlog.models import TransactionTemplate
from spendlog.schemas.transaction_template import (
    TemplateCreate,
    TemplateRead,
    TemplateUpdate,
)

router = APIRouter(prefix="/templates", tags=["templates"])


async def get_or_404(
    session: AsyncSession, user_id: int, template_id: int
) -> TransactionTemplate:
    template = await templates_crud.get(session, user_id, template_id)
    if template is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Template not found"
        )
    return template


async def ensure_category(
    session: AsyncSession, user_id: int, category_id: int
) -> None:
    if await category_crud.get(session, user_id, category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )


@router.get("", response_model=list[TemplateRead])
async def list_templates(
    session: SessionDep,
    user: CurrentUserDep,
) -> list[TransactionTemplate]:
    return await templates_crud.list_for_user(session, user.id)


@router.get("/{template_id}", response_model=TemplateRead)
async def get_template(
    template_id: int,
    session: SessionDep,
    user: CurrentUserDep,
) -> TransactionTemplate:
    return await get_or_404(session, user.id, template_id)


@router.post("", response_model=TemplateRead, status_code=status.HTTP_201_CREATED)
async def create_template(
    data: TemplateCreate, session: SessionDep, user: CurrentUserDep
) -> TransactionTemplate:
    await ensure_category(session, user.id, data.category_id)
    return await templates_crud.create(session, user.id, data)


@router.put("/{template_id}", response_model=TemplateRead)
async def update_template(
    template_id: int, data: TemplateUpdate, session: SessionDep, user: CurrentUserDep
) -> TransactionTemplate:
    template = await get_or_404(session, user.id, template_id)
    if data.category_id is not None:
        await ensure_category(session, user.id, data.category_id)
    return await templates_crud.update(session, template, data)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(template_id: int, session: SessionDep, user: CurrentUserDep):
    template = await get_or_404(session, user.id, template_id)
    await templates_crud.delete(session, template)
