from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.template import TemplateService


def get_template_service(uow: UowDep) -> TemplateService:
    return TemplateService(uow)


TemplateServiceDep = Annotated[TemplateService, Depends(get_template_service)]
