from typing import Annotated

from fastapi import APIRouter, Query, status

from spendlog.core.dependencies import (
    CurrentUserDep,
    TransactionServiceDep,
)
from spendlog.models import Transaction
from spendlog.schemas.transaction import (
    TransactionCreate,
    TransactionFilters,
    TransactionPage,
    TransactionRead,
    TransactionUpdate,
)

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=TransactionPage)
async def get_transaction_page(
    filters: Annotated[TransactionFilters, Query()],
    service: TransactionServiceDep,
    user: CurrentUserDep,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> TransactionPage:
    transactions, total = await service.get_page(user.id, filters, limit, offset)
    return TransactionPage(
        items=[TransactionRead.model_validate(t) for t in transactions],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{transaction_id}", response_model=TransactionRead)
async def get_transaction(
    transaction_id: int, service: TransactionServiceDep, user: CurrentUserDep
) -> Transaction:
    return await service.get(user.id, transaction_id)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TransactionRead)
async def create_transaction(
    data: TransactionCreate, service: TransactionServiceDep, user: CurrentUserDep
) -> Transaction:
    return await service.create(user.id, data)


@router.put("/{transaction_id}", response_model=TransactionRead)
async def update_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    service: TransactionServiceDep,
    user: CurrentUserDep,
) -> Transaction:
    return await service.update(user.id, transaction_id, data)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: int, service: TransactionServiceDep, user: CurrentUserDep
) -> None:
    await service.delete(user.id, transaction_id)
