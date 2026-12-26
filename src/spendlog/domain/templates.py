from spendlog.domain import names

TEMPLATE_NAME_MAX_LENGTH = 100
MAX_TAGS_PER_TEMPLATE = 5


def validate_template_name(name: str) -> str:
    return names.validate_name(name, TEMPLATE_NAME_MAX_LENGTH)


def normalize_template_name(name: str) -> str:
    return names.normalize_name(name)


def normalize_tag_ids(tag_ids: list[int]) -> list[int]:
    return names.normalize_ids(tag_ids, MAX_TAGS_PER_TEMPLATE)
