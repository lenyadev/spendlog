import pytest

from spendlog.domain import tags
from spendlog.domain.exceptions import BusinessRuleError


def test_tag_name_max_length():
    assert len(tags.validate_tag_name("a" * 32)) == 32
    with pytest.raises(BusinessRuleError):
        tags.validate_tag_name("a" * 33)


def test_tags_per_transaction_limit():
    assert len(tags.normalize_tag_ids([1, 2, 3, 4, 5])) == 5
    with pytest.raises(BusinessRuleError):
        tags.normalize_tag_ids([1, 2, 3, 4, 5, 6])
