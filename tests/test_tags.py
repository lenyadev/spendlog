import pytest

from spendlog.domain import tags


def test_tag_name_max_length():
    assert len(tags.validate_tag_name("a" * 32)) == 32
    with pytest.raises(ValueError):
        tags.validate_tag_name("a" * 33)


def test_tags_per_transaction_limit():
    assert len(tags.normalize_tag_ids([1, 2, 3, 4, 5])) == 5
    with pytest.raises(ValueError):
        tags.normalize_tag_ids([1, 2, 3, 4, 5, 6])
