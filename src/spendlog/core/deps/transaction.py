from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.transaction import TransactionService


def get_transaction_service(uow: UowDep) -> TransactionService:
    return TransactionService(uow)


TransactionServiceDep = Annotated[TransactionService, Depends(get_transaction_service)]
