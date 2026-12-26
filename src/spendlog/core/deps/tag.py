from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.tag import TagService


def get_tag_service(uow: UowDep) -> TagService:
    return TagService(uow)


TagServiceDep = Annotated[TagService, Depends(get_tag_service)]
