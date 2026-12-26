import pytest

from spendlog.domain.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)
from spendlog.services.tag import TagService


async def test_create_tag_returns_tag(tag_service: TagService, user):
    tag = await tag_service.create(user.id, "кофе")
    assert tag.name == "кофе"
    assert tag.user_id == user.id


async def test_create_tag_trims_name(tag_service: TagService, user):
    tag = await tag_service.create(user.id, "  кофе  ")
    assert tag.name == "кофе"


async def test_create_tag_empty_name_raises(tag_service: TagService, user):
    with pytest.raises(BusinessRuleError, match="cannot be empty"):
        await tag_service.create(user.id, "   ")


async def test_create_tag_too_long_raises(tag_service: TagService, user):
    with pytest.raises(BusinessRuleError, match="at most"):
        await tag_service.create(user.id, "a" * 33)


async def test_create_tag_duplicate_raises(tag_service: TagService, user, tag):
    with pytest.raises(ConflictError, match="already exists"):
        await tag_service.create(user.id, "кофе")


async def test_create_tag_duplicate_different_case_raises(
    tag_service: TagService, user, tag
):
    with pytest.raises(ConflictError):
        await tag_service.create(user.id, "Кофе")


async def test_create_tag_same_name_other_user_allowed(
    tag_service: TagService, user, other_user, tag
):
    other_tag = await tag_service.create(other_user.id, "кофе")
    assert other_tag.user_id == other_user.id


async def test_get_tag_returns_tag(tag_service: TagService, user, tag):
    found = await tag_service.get(user.id, tag.id)
    assert found.id == tag.id


async def test_get_tag_foreign_user_raises(tag_service: TagService, other_user, tag):
    with pytest.raises(NotFoundError, match="Tag not found"):
        await tag_service.get(other_user.id, tag.id)


async def test_get_tag_nonexistent_raises(tag_service: TagService, user):
    with pytest.raises(NotFoundError):
        await tag_service.get(user.id, 999999)


async def test_list_tags_returns_only_own(
    tag_service: TagService, user, other_user, tag
):
    await tag_service.create(other_user.id, "чужой")
    tags = await tag_service.list(user.id)
    assert [t.name for t in tags] == ["кофе"]


async def test_update_tag_renames(tag_service: TagService, user, tag):
    updated = await tag_service.update(user.id, tag.id, "чай")
    assert updated.name == "чай"


async def test_update_tag_duplicate_raises(tag_service: TagService, user, tag):
    await tag_service.create(user.id, "чай")
    with pytest.raises(ConflictError):
        await tag_service.update(user.id, tag.id, "чай")


async def test_update_tag_same_name_different_case_allowed(
    tag_service: TagService, user, tag
):
    updated = await tag_service.update(user.id, tag.id, "Кофе")
    assert updated.name == "Кофе"


async def test_update_tag_foreign_user_raises(tag_service: TagService, other_user, tag):
    with pytest.raises(NotFoundError):
        await tag_service.update(other_user.id, tag.id, "чай")


async def test_delete_tag_removes(tag_service: TagService, user, tag):
    await tag_service.delete(user.id, tag.id)
    with pytest.raises(NotFoundError):
        await tag_service.get(user.id, tag.id)


async def test_delete_tag_foreign_user_raises(tag_service: TagService, other_user, tag):
    with pytest.raises(NotFoundError):
        await tag_service.delete(other_user.id, tag.id)
