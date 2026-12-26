import pytest

from spendlog.domain.enums import CategoryGroup, CategoryIcon
from spendlog.domain.exceptions import ConflictError, NotFoundError
from spendlog.repositories.category import CategoryRepository
from spendlog.schemas.category import CategoryCreate, CategoryUpdate
from spendlog.services.category import CategoryService

# create


async def test_create_category(category_service: CategoryService, user):
    data = CategoryCreate(
        name="Food", group=CategoryGroup.NEEDS, icon=CategoryIcon.FOOD
    )
    category = await category_service.create(user.id, data)
    assert category.name == "Food"
    assert category.group == CategoryGroup.NEEDS
    assert category.icon == CategoryIcon.FOOD
    assert category.user_id == user.id


async def test_create_category_trims_name(category_service: CategoryService, user):
    data = CategoryCreate(name="  Food  ")
    category = await category_service.create(user.id, data)
    assert category.name == "Food"


async def test_create_category_duplicate_raises(
    category_service: CategoryService, user, category
):
    with pytest.raises(ConflictError, match="already exists"):
        await category_service.create(user.id, CategoryCreate(name="Food"))


async def test_create_category_duplicate_different_case_raises(
    category_service: CategoryService, user, category
):
    with pytest.raises(ConflictError):
        await category_service.create(user.id, CategoryCreate(name="food"))


async def test_create_category_same_name_other_user_allowed(
    category_service: CategoryService, other_user, category
):
    created = await category_service.create(other_user.id, CategoryCreate(name="Food"))
    assert created.user_id == other_user.id


# get / list


async def test_get_category(category_service: CategoryService, user, category):
    found = await category_service.get(user.id, category.id)
    assert found.id == category.id


async def test_get_category_foreign_user_raises(
    category_service: CategoryService, other_user, category
):
    with pytest.raises(NotFoundError, match="Category not found"):
        await category_service.get(other_user.id, category.id)


async def test_get_category_nonexistent_raises(category_service: CategoryService, user):
    with pytest.raises(NotFoundError):
        await category_service.get(user.id, 999999)


async def test_list_categories_returns_only_own(
    category_service: CategoryService, user, other_user, category, other_category
):
    categories = await category_service.list(user.id)
    assert [c.id for c in categories] == [category.id]


# update


async def test_update_category_name(category_service: CategoryService, user, category):
    updated = await category_service.update(
        user.id, category.id, CategoryUpdate(name="Groceries")
    )
    assert updated.name == "Groceries"


async def test_update_category_trims_name(
    category_service: CategoryService, user, category
):
    updated = await category_service.update(
        user.id, category.id, CategoryUpdate(name="  Groceries  ")
    )
    assert updated.name == "Groceries"


async def test_update_category_duplicate_raises(
    category_service: CategoryService, user, category
):
    other = await category_service.create(user.id, CategoryCreate(name="Taxi"))
    with pytest.raises(ConflictError, match="already exists"):
        await category_service.update(user.id, other.id, CategoryUpdate(name="Food"))


async def test_update_category_group(category_service: CategoryService, user, category):
    updated = await category_service.update(
        user.id,
        category.id,
        CategoryUpdate(name=category.name, group=CategoryGroup.WANTS),
    )
    assert updated.group == CategoryGroup.WANTS


async def test_update_category_clears_group(
    category_service: CategoryService, user, session
):
    from spendlog.models import Category

    cat = Category(user_id=user.id, name="Temp", group=CategoryGroup.FUTURE)
    CategoryRepository(session).add(cat)
    await session.flush()

    updated = await category_service.update(
        user.id, cat.id, CategoryUpdate(name=cat.name, group=None)
    )
    assert updated.group is None


async def test_update_category_clears_icon(
    category_service: CategoryService, user, session
):
    from spendlog.models import Category

    cat = Category(user_id=user.id, name="Temp", icon=CategoryIcon.FOOD)
    CategoryRepository(session).add(cat)
    await session.flush()

    updated = await category_service.update(
        user.id, cat.id, CategoryUpdate(name=cat.name, icon=None)
    )
    assert updated.icon is None


async def test_update_category_foreign_user_raises(
    category_service: CategoryService, other_user, category
):
    with pytest.raises(NotFoundError):
        await category_service.update(
            other_user.id, category.id, CategoryUpdate(name="X")
        )


# delete


async def test_delete_category(category_service: CategoryService, user, category):
    await category_service.delete(user.id, category.id)
    with pytest.raises(NotFoundError):
        await category_service.get(user.id, category.id)


async def test_delete_category_foreign_user_raises(
    category_service: CategoryService, other_user, category
):
    with pytest.raises(NotFoundError):
        await category_service.delete(other_user.id, category.id)


async def test_delete_category_with_transactions_raises(
    category_service: CategoryService, user, category, transaction, session
):
    with pytest.raises(ConflictError, match="transactions"):
        await category_service.delete(user.id, category.id)
