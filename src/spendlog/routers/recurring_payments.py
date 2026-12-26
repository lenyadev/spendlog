from fastapi import APIRouter, status

from spendlog.core.deps import (
    CurrentUserDep,
    RecurringPaymentServiceDep,
)
from spendlog.models import RecurringPayment
from spendlog.schemas.recurring_payment import (
    RecurringPaymentCreate,
    RecurringPaymentRead,
    RecurringPaymentUpdate,
)

router = APIRouter(prefix="/recurring-payments", tags=["recurring-payments"])


@router.get("", response_model=list[RecurringPaymentRead])
async def list_recurring_payments(
    service: RecurringPaymentServiceDep, user: CurrentUserDep
) -> list[RecurringPayment]:
    return await service.list(user.id)


@router.post(
    "", response_model=RecurringPaymentRead, status_code=status.HTTP_201_CREATED
)
async def create_recurring_payment(
    data: RecurringPaymentCreate,
    service: RecurringPaymentServiceDep,
    user: CurrentUserDep,
) -> RecurringPayment:
    return await service.create(user.id, data)


@router.get("/{recurring_id}", response_model=RecurringPaymentRead)
async def get_recurring_payment(
    recurring_id: int,
    service: RecurringPaymentServiceDep,
    user: CurrentUserDep,
) -> RecurringPayment:
    return await service.get(user.id, recurring_id)


@router.put("/{recurring_id}", response_model=RecurringPaymentRead)
async def update_recurring_payment(
    recurring_id: int,
    data: RecurringPaymentUpdate,
    service: RecurringPaymentServiceDep,
    user: CurrentUserDep,
) -> RecurringPayment:
    return await service.update(user.id, recurring_id, data)


@router.delete("/{recurring_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recurring_payment(
    recurring_id: int,
    service: RecurringPaymentServiceDep,
    user: CurrentUserDep,
) -> None:
    await service.delete(user.id, recurring_id)
