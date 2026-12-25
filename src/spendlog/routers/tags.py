from fastapi import APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.crud import tags as tags_crud
from spendlog.dependencies import CurrentUserDep, SessionDep
from spendlog.models import Tag
from spendlog.schemas.tag import TagCreate, TagRead, TagUpdate

router = APIRouter(prefix="/tags", tags=["tags"])


async def get_or_404(session: AsyncSession, user_id: int, tag_id: int) -> Tag:
    tag = await tags_crud.get(session, user_id, tag_id)
    if tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )
    return tag


@router.get("", response_model=list[TagRead])
async def list_tags(session: SessionDep, user: CurrentUserDep) -> list[Tag]:
    return await tags_crud.list_for_user(session, user.id)


@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
async def create_tag(data: TagCreate, session: SessionDep, user: CurrentUserDep) -> Tag:
    return await tags_crud.create(session, user.id, data.name)


@router.patch("/{tag_id}", response_model=TagRead)
async def update_tag(
    tag_id: int, data: TagUpdate, session: SessionDep, user: CurrentUserDep
) -> Tag:
    tag = await tags_crud.get(session, user.id, tag_id)
    if tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )
    return await tags_crud.update(session, tag, data.name)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(tag_id: int, session: SessionDep, user: CurrentUserDep) -> None:
    tag = await tags_crud.get(session, user.id, tag_id)
    if tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )
    await tags_crud.delete(session, tag)
