from typing import Annotated

from fastapi import Depends

from spendlog.core.deps.uow import UowDep
from spendlog.services.recurring_payment import RecurringPaymentService


def get_recurring_payment_service(uow: UowDep) -> RecurringPaymentService:
    return RecurringPaymentService(uow)


RecurringPaymentServiceDep = Annotated[
    RecurringPaymentService, Depends(get_recurring_payment_service)
]
