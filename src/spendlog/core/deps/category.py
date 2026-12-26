from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.category import CategoryService


def get_category_service(uow: UowDep) -> CategoryService:
    return CategoryService(uow)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]
