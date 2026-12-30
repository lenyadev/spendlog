from decimal import Decimal

import pytest

from spendlog.domain.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)
from spendlog.models.transaction import TransactionType
from spendlog.repositories.tag import TagRepository
from spendlog.schemas.transaction_template import TemplateCreate, TemplateUpdate
from spendlog.services.template import TemplateService


def make_create(category_id: int, **overrides) -> TemplateCreate:
    data = {
        "name": "Кофе утром",
        "category_id": category_id,
        "type": TransactionType.EXPENSE,
        "amount": Decimal("250.00"),
        "comment": "каждый день",
    } | overrides
    return TemplateCreate(**data)


# create


async def test_create_template(template_service: TemplateService, user, category):
    template = await template_service.create(user.id, make_create(category.id))
    assert template.name == "Кофе утром"
    assert template.amount == Decimal("250.00")
    assert template.category_id == category.id
    assert template.tags == []


async def test_create_template_without_amount(
    template_service: TemplateService, user, category
):
    template = await template_service.create(
        user.id, make_create(category.id, amount=None)
    )
    assert template.amount is None


async def test_create_template_with_tags(
    template_service: TemplateService, user, category, tag
):
    template = await template_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    assert [t.name for t in template.tags] == ["кофе"]


async def test_create_template_foreign_category_raises(
    template_service: TemplateService, user, other_category
):
    with pytest.raises(NotFoundError, match="Category not found"):
        await template_service.create(user.id, make_create(other_category.id))


async def test_create_template_foreign_tag_raises(
    template_service: TemplateService, user, category, other_tag
):
    with pytest.raises(BusinessRuleError, match="tag not found"):
        await template_service.create(
            user.id, make_create(category.id, tag_ids=[other_tag.id])
        )


async def test_create_template_more_than_five_tags_raises(
    template_service: TemplateService, user, category
):
    with pytest.raises(BusinessRuleError, match="max number of ids"):
        await template_service.create(
            user.id, make_create(category.id, tag_ids=[1, 2, 3, 4, 5, 6])
        )


async def test_create_template_duplicate_raises(
    template_service: TemplateService, user, category
):
    await template_service.create(user.id, make_create(category.id, name="Кофе"))
    with pytest.raises(ConflictError, match="already exists"):
        await template_service.create(user.id, make_create(category.id, name="Кофе"))


async def test_create_template_duplicate_different_case_raises(
    template_service: TemplateService, user, category
):
    await template_service.create(user.id, make_create(category.id, name="Кофе"))
    with pytest.raises(ConflictError):
        await template_service.create(user.id, make_create(category.id, name="кофе"))


async def test_create_template_empty_name_raises(
    template_service: TemplateService, user, category
):
    with pytest.raises(BusinessRuleError, match="cannot be empty"):
        await template_service.create(user.id, make_create(category.id, name="   "))


# get / list


async def test_get_template(template_service: TemplateService, user, category):
    template = await template_service.create(user.id, make_create(category.id))
    found = await template_service.get(user.id, template.id)
    assert found.id == template.id


async def test_get_template_foreign_user_raises(
    template_service: TemplateService, other_user, user, category
):
    template = await template_service.create(user.id, make_create(category.id))
    with pytest.raises(NotFoundError, match="Template not found"):
        await template_service.get(other_user.id, template.id)


async def test_list_templates_returns_only_own(
    template_service: TemplateService,
    user,
    other_user,
    category,
    other_category,
):
    await template_service.create(user.id, make_create(category.id, name="A"))
    await template_service.create(
        other_user.id, make_create(other_category.id, name="B")
    )

    templates = await template_service.list(user.id)
    assert [t.name for t in templates] == ["A"]


async def test_list_templates_sorted_by_name(
    template_service: TemplateService, user, category
):
    await template_service.create(user.id, make_create(category.id, name="coffee"))
    await template_service.create(user.id, make_create(category.id, name="auto"))
    await template_service.create(user.id, make_create(category.id, name="salary"))

    templates = await template_service.list(user.id)
    assert [t.name for t in templates] == ["auto", "coffee", "salary"]


# update


async def test_update_template_name(template_service: TemplateService, user, category):
    template = await template_service.create(user.id, make_create(category.id))
    updated = await template_service.update(
        user.id, template.id, TemplateUpdate(name="Чай вечером")
    )
    assert updated.name == "Чай вечером"


async def test_update_template_duplicate_raises(
    template_service: TemplateService, user, category
):
    await template_service.create(user.id, make_create(category.id, name="A"))
    template = await template_service.create(
        user.id, make_create(category.id, name="B")
    )
    with pytest.raises(ConflictError):
        await template_service.update(user.id, template.id, TemplateUpdate(name="A"))


async def test_update_template_same_name_different_case_allowed(
    template_service: TemplateService, user, category
):
    template = await template_service.create(
        user.id, make_create(category.id, name="Кофе")
    )
    updated = await template_service.update(
        user.id, template.id, TemplateUpdate(name="кофе")
    )
    assert updated.name == "кофе"


async def test_update_template_category(
    template_service: TemplateService, user, category, session
):
    from spendlog.models import Category
    from spendlog.repositories.category import CategoryRepository

    other_cat = Category(user_id=user.id, name="Taxi")
    CategoryRepository(session).add(other_cat)
    await session.flush()

    template = await template_service.create(user.id, make_create(category.id))
    updated = await template_service.update(
        user.id, template.id, TemplateUpdate(category_id=other_cat.id)
    )
    assert updated.category_id == other_cat.id


async def test_update_template_foreign_category_raises(
    template_service: TemplateService, user, category, other_category
):
    template = await template_service.create(user.id, make_create(category.id))
    with pytest.raises(NotFoundError, match="Category not found"):
        await template_service.update(
            user.id, template.id, TemplateUpdate(category_id=other_category.id)
        )


async def test_update_template_keeps_tags_when_none(
    template_service: TemplateService, user, category, tag
):
    template = await template_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    updated = await template_service.update(
        user.id, template.id, TemplateUpdate(amount=Decimal("300.00"))
    )
    assert [t.name for t in updated.tags] == ["кофе"]


async def test_update_template_replaces_tags(
    template_service: TemplateService, user, category, tag, session
):
    tag_b = await TagRepository(session).create(user.id, "работа")
    await session.flush()

    template = await template_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    updated = await template_service.update(
        user.id, template.id, TemplateUpdate(tag_ids=[tag_b.id])
    )
    assert [t.name for t in updated.tags] == ["работа"]


async def test_update_template_clears_tags(
    template_service: TemplateService, user, category, tag
):
    template = await template_service.create(
        user.id, make_create(category.id, tag_ids=[tag.id])
    )
    updated = await template_service.update(
        user.id, template.id, TemplateUpdate(tag_ids=[])
    )
    assert updated.tags == []


async def test_update_template_foreign_user_raises(
    template_service: TemplateService, other_user, user, category
):
    template = await template_service.create(user.id, make_create(category.id))
    with pytest.raises(NotFoundError):
        await template_service.update(
            other_user.id, template.id, TemplateUpdate(name="X")
        )


# delete


async def test_delete_template(template_service: TemplateService, user, category):
    template = await template_service.create(user.id, make_create(category.id))
    await template_service.delete(user.id, template.id)
    with pytest.raises(NotFoundError):
        await template_service.get(user.id, template.id)


async def test_delete_template_foreign_user_raises(
    template_service: TemplateService, other_user, user, category
):
    template = await template_service.create(user.id, make_create(category.id))
    with pytest.raises(NotFoundError):
        await template_service.delete(other_user.id, template.id)
