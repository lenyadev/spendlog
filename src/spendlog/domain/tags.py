from spendlog.domain import names

TAG_NAME_MAX_LENGTH = 32
MAX_TAGS_PER_TRANSACTION = 5


def validate_tag_name(name: str) -> str:
    return names.validate_name(name, TAG_NAME_MAX_LENGTH)


def normalize_tag_name(name: str) -> str:
    return names.normalize_name(name)


def normalize_tag_ids(tag_ids: list[int]) -> list[int]:
    return names.normalize_ids(tag_ids, MAX_TAGS_PER_TRANSACTION)
