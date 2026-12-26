from enum import StrEnum


class TransactionType(StrEnum):
    EXPENSE = "expense"
    INCOME = "income"


class CategoryGroup(StrEnum):
    NEEDS = "needs"
    WANTS = "wants"
    FUTURE = "future"


class CategoryIcon(StrEnum):
    FOOD = "food"
    TRANSPORT = "transport"
    HOUSING = "housing"
    HEALTH = "health"
    SHOPPING = "shopping"
    ENTERTAINMENT = "entertainment"
    TELECOM = "telecom"
    EDUCATION = "education"
    CLOTHES = "clothes"
    GIFTS = "gifts"
    SPORT = "sport"
    TRAVEL = "travel"
    PETS = "pets"
    SALARY = "salary"
    SAVINGS = "savings"
    OTHER = "other"


class LimitPeriodType(StrEnum):
    MONTH = "month"
    WEEK = "week"
    CUSTOM = "custom"


class RecurringFrequency(StrEnum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
