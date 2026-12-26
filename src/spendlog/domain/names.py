from spendlog.domain.exceptions import BusinessRuleError


def validate_name(name: str, max_length: int) -> str:
    name = name.strip()
    if not name:
        raise BusinessRuleError("name cannot be empty")
    if len(name) > max_length:
        raise BusinessRuleError(f"name must be at most {max_length} chars")
    return name


def normalize_name(name: str) -> str:
    return name.strip().lower()


def normalize_ids(ids: list[int], max_count: int) -> list[int]:
    unique = list(set(ids))
    if len(unique) > max_count:
        raise BusinessRuleError(f"max number of ids is {max_count}")
    return unique
