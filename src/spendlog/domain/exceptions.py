class DomainError(Exception):
    """База для доменных ошибок."""


class NotFoundError(DomainError):
    """Ресурс не найден."""


class ConflictError(DomainError):
    """Конфликт: дубль, нарушение уникальности."""


class BusinessRuleError(DomainError):
    """Нарушение бизнес-правила."""
