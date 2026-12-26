import pytest

from spendlog.domain import names
from spendlog.domain.exceptions import BusinessRuleError


@pytest.mark.parametrize(
    ("name", "max_length", "expected"),
    [
        ("кофе", 32, "кофе"),
        (" кофе ", 32, "кофе"),
        ("a" * 32, 32, "a" * 32),
        ("Кофе", 32, "Кофе"),
        ("кофе с молоком", 32, "кофе с молоком"),
        ("a" * 100, 100, "a" * 100),
    ],
)
def test_validate_name_ok(name, max_length, expected):
    assert names.validate_name(name, max_length) == expected


@pytest.mark.parametrize(
    ("name", "max_length"),
    [
        ("", 32),
        (" ", 32),
        ("a" * 33, 32),
        ("a" * 101, 100),
    ],
)
def test_validate_name_invalid(name, max_length):
    with pytest.raises(BusinessRuleError):
        names.validate_name(name, max_length)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Кофе", "кофе"),
        ("КОФЕ", "кофе"),
        (" Кофе ", "кофе"),
        ("кофе", "кофе"),
        ("Кофе С Молоком", "кофе с молоком"),
    ],
)
def test_normalize_name(name, expected):
    assert names.normalize_name(name) == expected


def test_normalize_ids_dedup():
    assert set(names.normalize_ids([1, 1, 2], 5)) == {1, 2}


def test_normalize_ids_limit_ok():
    assert set(names.normalize_ids([1, 2, 3, 4, 5], 5)) == {1, 2, 3, 4, 5}


def test_normalize_ids_limit_exceeded():
    with pytest.raises(BusinessRuleError):
        names.normalize_ids([1, 2, 3, 4, 5, 6], 5)


def test_normalize_ids_empty():
    assert names.normalize_ids([], 5) == []
