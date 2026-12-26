from fastapi import APIRouter, status

from spendlog.core.dependencies import CurrentUserDep, TagServiceDep
from spendlog.models import Tag
from spendlog.schemas.tag import TagCreate, TagRead, TagUpdate

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("", response_model=list[TagRead])
async def list_tags(service: TagServiceDep, user: CurrentUserDep) -> list[Tag]:
    return await service.list(user.id)


@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
async def create_tag(
    data: TagCreate, service: TagServiceDep, user: CurrentUserDep
) -> Tag:
    return await service.create(user.id, data.name)


@router.patch("/{tag_id}", response_model=TagRead)
async def update_tag(
    tag_id: int,
    data: TagUpdate,
    service: TagServiceDep,
    user: CurrentUserDep,
) -> Tag:
    return await service.update(user.id, tag_id, data.name)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(tag_id: int, service: TagServiceDep, user: CurrentUserDep) -> None:
    await service.delete(user.id, tag_id)
