from datetime import UTC, datetime
from decimal import Decimal

import pytest

from spendlog.domain.exceptions import BusinessRuleError, NotFoundError
from spendlog.models import Category
from spendlog.models.transaction import TransactionType
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.tag import TagRepository
from spendlog.schemas.transaction import (
    TransactionCreate,
    TransactionFilters,
    TransactionUpdate,
)
from spendlog.services.transaction import TransactionService


def make_create(category_id: int, **overrides) -> TransactionCreate:
    data = {
        "type": TransactionType.EXPENSE,
        "amount": Decimal("10.50"),
        "date": datetime(2026, 11, 5, 12, tzinfo=UTC),
        "category_id": category_id,
        "comment": "lunch",
    } | overrides
    return TransactionCreate(**data)


# create


async def test_create_transaction(
    transaction_service: TransactionService, user, category
):
    tx = await transaction_service.create(user.id, make_create(category.id))
    assert tx.amount == Decimal("10.50")
    assert tx.category_id == category.id
    assert tx.tags == []


async def test_create_transaction_with_tags(
    transaction_service: TransactionService, user, category, tag
):
    tx = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    assert [t.name for t in tx.tags] == ["кофе"]


async def test_create_transaction_foreign_category_raises(
    transaction_service: TransactionService, user, other_category
):
    with pytest.raises(NotFoundError, match="Category not found"):
        await transaction_service.create(user.id, make_create(other_category.id))


async def test_create_transaction_foreign_tag_raises(
    transaction_service: TransactionService, user, category, other_tag
):
    with pytest.raises(BusinessRuleError, match="tag not found"):
        await transaction_service.create(
            user.id, make_create(category.id, tag_ids=[other_tag.id])
        )


async def test_create_transaction_more_than_five_tags_raises(
    transaction_service: TransactionService, user, category
):
    with pytest.raises(BusinessRuleError, match="max number of ids"):
        await transaction_service.create(
            user.id, make_create(category.id, tag_ids=[1, 2, 3, 4, 5, 6])
        )


async def test_create_transaction_deduplicates_tags(
    transaction_service: TransactionService, user, category, tag
):
    tx = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id, tag.id])
    )
    assert len(tx.tags) == 1


# get


async def test_get_transaction(
    transaction_service: TransactionService, user, transaction
):
    found = await transaction_service.get(user.id, transaction.id)
    assert found.id == transaction.id


async def test_get_transaction_foreign_user_raises(
    transaction_service: TransactionService, other_user, transaction
):
    with pytest.raises(NotFoundError, match="Transaction not found"):
        await transaction_service.get(other_user.id, transaction.id)


async def test_get_transaction_nonexistent_raises(
    transaction_service: TransactionService, user
):
    with pytest.raises(NotFoundError):
        await transaction_service.get(user.id, 999999)


# get_page / фильтры


async def test_get_page_empty(transaction_service: TransactionService, user):
    items, total = await transaction_service.get_page(
        user.id, TransactionFilters(), 50, 0
    )
    assert items == []
    assert total == 0


async def test_get_page_filter_by_type(
    transaction_service: TransactionService, user, category, transaction
):
    await transaction_service.create(
        user.id, make_create(category.id, type=TransactionType.INCOME)
    )

    items, total = await transaction_service.get_page(
        user.id, TransactionFilters(type=TransactionType.EXPENSE), 50, 0
    )
    assert total == 1
    assert items[0].id == transaction.id


async def test_get_page_filter_by_category(
    transaction_service: TransactionService, user, category, session
):

    other_cat = Category(user_id=user.id, name="Taxi")
    CategoryRepository(session).add(other_cat)
    await session.flush()

    tx1 = await transaction_service.create(user.id, make_create(category.id))
    await transaction_service.create(user.id, make_create(other_cat.id))

    items, total = await transaction_service.get_page(
        user.id, TransactionFilters(category_id=category.id), 50, 0
    )
    assert total == 1
    assert items[0].id == tx1.id


async def test_get_page_filter_by_tag_or(
    transaction_service: TransactionService,
    user,
    category,
    tag,
    session,
):
    tag_b = await TagRepository(session).create(user.id, "работа")
    await session.flush()

    tx_a = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    tx_b = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag_b.id])
    )
    tx_both = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id, tag_b.id])
    )
    await transaction_service.create(user.id, make_create(category.id))

    items, total = await transaction_service.get_page(
        user.id,
        TransactionFilters(tag_ids=[tag.id, tag_b.id]),
        50,
        0,
    )
    assert total == 3
    assert {t.id for t in items} == {tx_a.id, tx_b.id, tx_both.id}


async def test_get_page_search_by_comment(
    transaction_service: TransactionService, user, category
):
    tx = await transaction_service.create(
        user.id, make_create(category.id, comment="кофе с молоком")
    )
    await transaction_service.create(user.id, make_create(category.id, comment="обед"))

    items, total = await transaction_service.get_page(
        user.id, TransactionFilters(search="кофе"), 50, 0
    )
    assert total == 1
    assert items[0].id == tx.id


async def test_get_page_search_case_insensitive(
    transaction_service: TransactionService, user, category
):
    tx = await transaction_service.create(
        user.id, make_create(category.id, comment="Кофе")
    )

    items, total = await transaction_service.get_page(
        user.id, TransactionFilters(search="кофе"), 50, 0
    )
    assert total == 1
    assert items[0].id == tx.id


async def test_get_page_pagination(
    transaction_service: TransactionService, user, category
):
    for day in range(1, 6):
        await transaction_service.create(
            user.id,
            make_create(
                category.id,
                date=datetime(2026, 11, day, 12, tzinfo=UTC),
            ),
        )

    items, total = await transaction_service.get_page(
        user.id, TransactionFilters(), 2, 0
    )
    assert total == 5
    assert len(items) == 2


async def test_get_page_only_own_transactions(
    transaction_service: TransactionService,
    user,
    other_user,
    other_category,
    transaction,
):
    await transaction_service.create(other_user.id, make_create(other_category.id))

    items, total = await transaction_service.get_page(
        user.id, TransactionFilters(), 50, 0
    )
    assert total == 1
    assert items[0].id == transaction.id


# update


async def test_update_transaction_changes_amount(
    transaction_service: TransactionService, user, category, transaction
):
    data = TransactionUpdate(
        type=transaction.type,
        amount=Decimal("99.00"),
        date=transaction.date,
        category_id=category.id,
        comment="updated",
        tag_ids=None,
    )
    updated = await transaction_service.update(user.id, transaction.id, data)
    assert updated.amount == Decimal("99.00")
    assert updated.comment == "updated"


async def test_update_transaction_keeps_tags_when_none(
    transaction_service: TransactionService, user, category, tag
):
    tx = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    data = TransactionUpdate(
        type=tx.type,
        amount=tx.amount,
        date=tx.date,
        category_id=category.id,
        comment=tx.comment,
        tag_ids=None,
    )
    updated = await transaction_service.update(user.id, tx.id, data)
    assert [t.name for t in updated.tags] == ["кофе"]


async def test_update_transaction_replaces_tags(
    transaction_service: TransactionService,
    user,
    category,
    tag,
    session,
):
    tag_b = await TagRepository(session).create(user.id, "работа")
    await session.flush()

    tx = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    data = TransactionUpdate(
        type=tx.type,
        amount=tx.amount,
        date=tx.date,
        category_id=category.id,
        comment=tx.comment,
        tag_ids=[tag_b.id],
    )
    updated = await transaction_service.update(user.id, tx.id, data)
    assert [t.name for t in updated.tags] == ["работа"]


async def test_update_transaction_clears_tags(
    transaction_service: TransactionService, user, category, tag
):
    tx = await transaction_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    data = TransactionUpdate(
        type=tx.type,
        amount=tx.amount,
        date=tx.date,
        category_id=category.id,
        comment=tx.comment,
        tag_ids=[],
    )
    updated = await transaction_service.update(user.id, tx.id, data)
    assert updated.tags == []


async def test_update_transaction_foreign_category_raises(
    transaction_service: TransactionService, user, other_category, transaction
):
    data = TransactionUpdate(
        type=transaction.type,
        amount=transaction.amount,
        date=transaction.date,
        category_id=other_category.id,
        comment=transaction.comment,
        tag_ids=None,
    )
    with pytest.raises(NotFoundError, match="Category not found"):
        await transaction_service.update(user.id, transaction.id, data)


async def test_update_transaction_foreign_user_raises(
    transaction_service: TransactionService, other_user, category, transaction
):
    data = TransactionUpdate(
        type=transaction.type,
        amount=transaction.amount,
        date=transaction.date,
        category_id=category.id,
        comment=transaction.comment,
        tag_ids=None,
    )
    with pytest.raises(NotFoundError):
        await transaction_service.update(other_user.id, transaction.id, data)


# delete


async def test_delete_transaction(
    transaction_service: TransactionService, user, transaction
):
    await transaction_service.delete(user.id, transaction.id)
    with pytest.raises(NotFoundError):
        await transaction_service.get(user.id, transaction.id)


async def test_delete_transaction_foreign_user_raises(
    transaction_service: TransactionService, other_user, transaction
):
    with pytest.raises(NotFoundError):
        await transaction_service.delete(other_user.id, transaction.id)
