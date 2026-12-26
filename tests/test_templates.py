import pytest

from spendlog.domain import templates
from spendlog.domain.exceptions import BusinessRuleError


def test_tag_name_max_length():
    assert len(templates.validate_template_name("a" * 100)) == 100
    with pytest.raises(BusinessRuleError):
        templates.validate_template_name("a" * 101)


def test_tags_per_transaction_limit():
    assert len(templates.normalize_tag_ids([1, 2, 3, 4, 5])) == 5
    with pytest.raises(BusinessRuleError):
        templates.normalize_tag_ids([1, 2, 3, 4, 5, 6])
