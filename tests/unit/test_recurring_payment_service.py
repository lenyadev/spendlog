from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import select

from spendlog.domain.enums import TransactionType
from spendlog.domain.exceptions import (
    BusinessRuleError,
    NotFoundError,
)
from spendlog.domain.recurring import RecurringFrequency
from spendlog.models import Transaction
from spendlog.repositories.recurring_payment import RecurringPaymentRepository
from spendlog.schemas.recurring_payment import (
    RecurringPaymentCreate,
    RecurringPaymentUpdate,
)
from spendlog.services.recurring_payment import RecurringPaymentService


async def _latest_transaction_id(session, user_id: int) -> int:
    stmt = (
        select(Transaction.id)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.id.desc())
        .limit(1)
    )
    return await session.scalar(stmt)


def make_create(category_id: int, **overrides) -> RecurringPaymentCreate:
    data = {
        "name": "Аренда",
        "amount": Decimal("30000.00"),
        "category_id": category_id,
        "type": TransactionType.EXPENSE,
        "frequency": RecurringFrequency.MONTHLY,
        "next_due_date": date(2026, 12, 1),
    } | overrides
    return RecurringPaymentCreate(**data)


# create


async def test_create_recurring_payment(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    assert recurring.name == "Аренда"
    assert recurring.amount == Decimal("30000.00")
    assert recurring.frequency == RecurringFrequency.MONTHLY
    assert recurring.next_due_date == date(2026, 12, 1)
    assert recurring.day_of_month == 1
    assert recurring.is_active is True
    assert recurring.tags == []


async def test_create_recurring_payment_with_tags(
    recurring_payment_service: RecurringPaymentService, user, category, tag
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    assert [t.name for t in recurring.tags] == ["кофе"]


async def test_create_recurring_payment_foreign_category_raises(
    recurring_payment_service: RecurringPaymentService, user, other_category
):
    with pytest.raises(NotFoundError, match="Category not found"):
        await recurring_payment_service.create(user.id, make_create(other_category.id))


async def test_create_recurring_payment_foreign_tag_raises(
    recurring_payment_service: RecurringPaymentService, user, category, other_tag
):
    with pytest.raises(BusinessRuleError, match="tag not found"):
        await recurring_payment_service.create(
            user.id, make_create(category.id, tag_ids=[other_tag.id])
        )


async def test_create_recurring_payment_past_due_date_allowed(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id, next_due_date=date(2020, 1, 1))
    )
    assert recurring.next_due_date == date(2020, 1, 1)


# get / list


async def test_get_recurring_payment(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    found = await recurring_payment_service.get(user.id, recurring.id)
    assert found.id == recurring.id


async def test_get_recurring_payment_foreign_user_raises(
    recurring_payment_service: RecurringPaymentService,
    other_user,
    user,
    category,
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    with pytest.raises(NotFoundError, match="Recurring payment not found"):
        await recurring_payment_service.get(other_user.id, recurring.id)


async def test_list_recurring_payments_returns_only_own(
    recurring_payment_service: RecurringPaymentService,
    user,
    other_user,
    category,
    other_category,
):
    await recurring_payment_service.create(user.id, make_create(category.id, name="A"))
    await recurring_payment_service.create(
        other_user.id, make_create(other_category.id, name="B")
    )

    items = await recurring_payment_service.list(user.id)
    assert [r.name for r in items] == ["A"]


# update


async def test_update_recurring_payment_name(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    updated = await recurring_payment_service.update(
        user.id, recurring.id, RecurringPaymentUpdate(name="Новое имя")
    )
    assert updated.name == "Новое имя"


async def test_update_recurring_payment_next_due_date_updates_day_of_month(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id, next_due_date=date(2026, 12, 1))
    )
    updated = await recurring_payment_service.update(
        user.id, recurring.id, RecurringPaymentUpdate(next_due_date=date(2026, 12, 31))
    )
    assert updated.day_of_month == 31


async def test_update_recurring_payment_pause(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    updated = await recurring_payment_service.update(
        user.id, recurring.id, RecurringPaymentUpdate(is_active=False)
    )
    assert updated.is_active is False


async def test_update_recurring_payment_resume_advances_next_due_date(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id,
        make_create(
            category.id,
            frequency=RecurringFrequency.MONTHLY,
            next_due_date=date(2020, 1, 1),
        ),
    )
    await recurring_payment_service.update(
        user.id, recurring.id, RecurringPaymentUpdate(is_active=False)
    )
    updated = await recurring_payment_service.update(
        user.id, recurring.id, RecurringPaymentUpdate(is_active=True)
    )
    assert updated.is_active is True
    assert updated.next_due_date > date(2020, 1, 1)


async def test_update_recurring_payment_foreign_category_raises(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
    other_category,
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    with pytest.raises(NotFoundError, match="Category not found"):
        await recurring_payment_service.update(
            user.id,
            recurring.id,
            RecurringPaymentUpdate(category_id=other_category.id),
        )


async def test_update_recurring_payment_foreign_user_raises(
    recurring_payment_service: RecurringPaymentService,
    other_user,
    user,
    category,
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    with pytest.raises(NotFoundError):
        await recurring_payment_service.update(
            other_user.id, recurring.id, RecurringPaymentUpdate(name="X")
        )


async def test_update_recurring_payment_replaces_tags(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
    tag,
    session,
):
    from spendlog.repositories.tag import TagRepository

    tag_b = await TagRepository(session).create(user.id, "работа")
    await session.flush()

    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    updated = await recurring_payment_service.update(
        user.id, recurring.id, RecurringPaymentUpdate(tag_ids=[tag_b.id])
    )
    assert [t.name for t in updated.tags] == ["работа"]


# delete


async def test_delete_recurring_payment(
    recurring_payment_service: RecurringPaymentService, user, category
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    await recurring_payment_service.delete(user.id, recurring.id)
    with pytest.raises(NotFoundError):
        await recurring_payment_service.get(user.id, recurring.id)


async def test_delete_recurring_payment_foreign_user_raises(
    recurring_payment_service: RecurringPaymentService,
    other_user,
    user,
    category,
):
    recurring = await recurring_payment_service.create(
        user.id, make_create(category.id)
    )
    with pytest.raises(NotFoundError):
        await recurring_payment_service.delete(other_user.id, recurring.id)


# process_due


async def test_process_due_creates_transaction(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
):
    recurring = await recurring_payment_service.create(
        user.id,
        make_create(
            category.id,
            next_due_date=date(2026, 12, 1),
            frequency=RecurringFrequency.MONTHLY,
        ),
    )
    created = await recurring_payment_service.process_due(
        recurring.id, date(2026, 12, 1)
    )
    assert created == 1


async def test_process_due_advances_next_due_date(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
):
    recurring = await recurring_payment_service.create(
        user.id,
        make_create(
            category.id,
            next_due_date=date(2026, 12, 1),
            frequency=RecurringFrequency.MONTHLY,
        ),
    )
    await recurring_payment_service.process_due(recurring.id, date(2026, 12, 1))

    refreshed = await recurring_payment_service.get(user.id, recurring.id)
    assert refreshed.next_due_date == date(2027, 1, 1)
    assert refreshed.last_run_at is not None


async def test_process_due_catches_up_missed_periods(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
):
    recurring = await recurring_payment_service.create(
        user.id,
        make_create(
            category.id,
            next_due_date=date(2026, 9, 1),
            frequency=RecurringFrequency.MONTHLY,
        ),
    )
    created = await recurring_payment_service.process_due(
        recurring.id, date(2026, 12, 1)
    )
    assert created == 4  # Sep, Oct, Nov, Dec

    refreshed = await recurring_payment_service.get(user.id, recurring.id)
    assert refreshed.next_due_date == date(2027, 1, 1)


async def test_process_due_idempotent_on_rerun(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
    session,
):
    from spendlog.repositories.transaction import TransactionRepository

    recurring = await recurring_payment_service.create(
        user.id,
        make_create(
            category.id,
            next_due_date=date(2026, 12, 1),
            frequency=RecurringFrequency.MONTHLY,
        ),
    )
    await recurring_payment_service.process_due(recurring.id, date(2026, 12, 1))

    # Эмулируем повторный прогон за ту же дату: сбрасываем next_due_date назад
    repo = RecurringPaymentRepository(session)
    stored = await repo.get(user.id, recurring.id)
    stored.next_due_date = date(2026, 12, 1)
    await session.flush()

    created_again = await recurring_payment_service.process_due(
        recurring.id, date(2026, 12, 1)
    )
    assert created_again == 0

    tx_repo = TransactionRepository(session)
    exists = await tx_repo.exists_for_recurring(recurring.id, date(2026, 12, 1))
    assert exists is True


async def test_process_due_inactive_skips(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
):
    recurring = await recurring_payment_service.create(
        user.id,
        make_create(
            category.id,
            next_due_date=date(2026, 12, 1),
            frequency=RecurringFrequency.MONTHLY,
        ),
    )
    await recurring_payment_service.update(
        user.id, recurring.id, RecurringPaymentUpdate(is_active=False)
    )
    created = await recurring_payment_service.process_due(
        recurring.id, date(2026, 12, 1)
    )
    assert created == 0


async def test_process_due_copies_tags_to_transaction(
    recurring_payment_service: RecurringPaymentService,
    user,
    category,
    tag,
    session,
):
    from spendlog.repositories.transaction import TransactionRepository

    recurring = await recurring_payment_service.create(
        user.id,
        make_create(
            category.id,
            next_due_date=date(2026, 12, 1),
            frequency=RecurringFrequency.MONTHLY,
            tag_ids=[tag.id],
        ),
    )
    await recurring_payment_service.process_due(recurring.id, date(2026, 12, 1))

    tx_repo = TransactionRepository(session)
    tx = await tx_repo.get(user.id, (await _latest_transaction_id(session, user.id)))
    assert [t.name for t in tx.tags] == ["кофе"]
