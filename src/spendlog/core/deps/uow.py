from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.session import SessionDep
from spendlog.core.uow import UnitOfWork


async def get_uow(session: SessionDep) -> AsyncGenerator[UnitOfWork]:
    async with UnitOfWork(session) as uow:
        yield uow


UowDep = Annotated[UnitOfWork, Depends(get_uow)]
