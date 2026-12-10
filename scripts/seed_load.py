"""Заполнение нагрузочной БД тестовыми операциями.

Запуск: SEED_EMAILS=main@example.com,noise1@example.com just seed-load

- Первый email получает SEED_COUNT операций (по умолчанию 100000),
  остальные по NOISE_COUNT (по умолчанию 500): так индексы по user_id
  проверяются в реалистичных условиях.
- Пользователи регистрируются через API автоматически; если у них нет
  категорий, скрипт создаст базовый набор в БД сам.
- Скрипт работает только с БД spendlog_load и перед вставкой удаляет
  старые операции этих пользователей, поэтому его можно запускать повторно.
"""

import asyncio
import os
import random
import sys
import time
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import httpx
from sqlalchemy import Column, DateTime, MetaData, Table, delete, insert, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine

from spendlog.settings import get_settings

# ---------------------------------------------------------------------------
# Настройки под твою схему: поправь имена, если у тебя другие
# ---------------------------------------------------------------------------
ALLOWED_DB = "spendlog_load"

USERS_TABLE = "users"
USERS_EMAIL_COLUMN = "email"
CATEGORIES_TABLE = "categories"
CATEGORIES_USER_COLUMN = "user_id"
TRANSACTIONS_TABLE = "transactions"

API_URL = os.environ.get("API_URL", "http://localhost:8000")
REGISTER_PATH = "/auth/register"
BENCH_PASSWORD = os.environ.get("BENCH_PASSWORD", "benchmark123")

DEFAULT_CATEGORIES = [
    {"name": "Продукты", "type": "expense"},
    {"name": "Транспорт", "type": "expense"},
    {"name": "Кафе", "type": "expense"},
    {"name": "Зарплата", "type": "income"},
]

# роль -> имя колонки в таблице операций
COLUMNS = {
    "user": "user_id",
    "category": "category_id",
    "amount": "amount",
    "kind": "type",
    "date": "date",
    "comment": "comment",
}
KIND_EXPENSE = "expense"
KIND_INCOME = "income"

# Другие обязательные колонки: значение или функция без аргументов,
# например {"created_at": lambda: datetime.now(UTC)}
EXTRA_VALUES: dict[str, object] = {}

# Колонки, которые база заполняет сама (идентификатор и т.п.)
AUTO_COLUMNS = {"id"}
# ---------------------------------------------------------------------------

SEED = 42
DAYS_BACK = 3 * 365
INCOME_SHARE = 0.1
BATCH_SIZE = 5000
MAIN_COUNT = int(os.environ.get("SEED_COUNT", "100000"))
NOISE_COUNT = int(os.environ.get("NOISE_COUNT", "500"))

# Суммы в копейках: расход 1-5000, доход 30000-100000
EXPENSE_KOPECKS = (100, 500_000)
INCOME_KOPECKS = (3_000_000, 10_000_000)

DESCRIPTIONS = [
    "Продукты",
    "Кофе",
    "Такси",
    "Проезд",
    "Интернет",
    "Подписка",
    "Аптека",
    "Обед",
    "Одежда",
    "Подарок",
    "Кино",
    "Коммуналка",
]


def needs_value(column: Column) -> bool:
    """Колонка обязательна, а база сама значение не подставит."""
    return (
        not column.nullable
        and column.server_default is None
        and column.identity is None
        and not (column.primary_key and column.autoincrement is True)
        and column.name not in AUTO_COLUMNS
    )


def check_schema(transactions: Table) -> None:
    missing_columns = [name for name in COLUMNS.values() if name not in transactions.c]
    if missing_columns:
        sys.exit(
            f"В таблице {TRANSACTIONS_TABLE} нет колонок {missing_columns}. "
            "Поправь блок COLUMNS в начале скрипта."
        )

    provided = set(COLUMNS.values()) | set(EXTRA_VALUES)
    required = [
        column.name
        for column in transactions.columns
        if needs_value(column) and column.name not in provided
    ]
    if required:
        sys.exit(
            f"Обязательные колонки без значения: {required}. "
            "Добавь их в EXTRA_VALUES (значение или функция без аргументов)."
        )


def make_rows(
    rng: random.Random,
    user_id: int,
    category_ids: Sequence[int],
    count: int,
    date_column: Column,
) -> list[dict]:
    is_datetime = isinstance(date_column.type, DateTime)
    timezone_aware = bool(getattr(date_column.type, "timezone", False))
    now = datetime.now(UTC)

    rows = []
    for _ in range(count):
        moment = now - timedelta(
            days=rng.randint(0, DAYS_BACK), minutes=rng.randint(0, 1439)
        )
        if is_datetime:
            date_value = moment if timezone_aware else moment.replace(tzinfo=None)
        else:
            date_value = moment.date()

        is_income = rng.random() < INCOME_SHARE
        low, high = INCOME_KOPECKS if is_income else EXPENSE_KOPECKS
        amount = (Decimal(rng.randint(low, high)) / 100).quantize(Decimal("0.01"))

        row = {
            COLUMNS["user"]: user_id,
            COLUMNS["category"]: rng.choice(category_ids),
            COLUMNS["amount"]: amount,
            COLUMNS["kind"]: KIND_INCOME if is_income else KIND_EXPENSE,
            COLUMNS["date"]: date_value,
            COLUMNS["comment"]: rng.choice(DESCRIPTIONS),
        }
        for name, value in EXTRA_VALUES.items():
            row[name] = value() if callable(value) else value
        rows.append(row)
    return rows


async def ensure_users_via_api(emails: Sequence[str]) -> None:
    async with httpx.AsyncClient(base_url=API_URL, timeout=10.0) as client:
        for email in emails:
            resp = await client.post(
                REGISTER_PATH,
                json={"email": email, "password": BENCH_PASSWORD},
            )
            if resp.status_code not in (200, 201, 400, 409):
                sys.exit(f"Ошибка регистрации {email}: {resp.status_code} {resp.text}")


async def load_user_ids(
    conn: AsyncConnection, users: Table, emails: Sequence[str]
) -> dict[str, int]:
    await ensure_users_via_api(emails)

    email_column = users.c[USERS_EMAIL_COLUMN]
    result = await conn.execute(
        select(users.c.id, email_column).where(email_column.in_(emails))
    )
    found = {email: user_id for user_id, email in result}
    missing = [email for email in emails if email not in found]
    if missing:
        sys.exit(
            f"Пользователи {missing} не появились в {ALLOWED_DB}. "
            "Проверь, что API запущен именно с DATABASE_URL от spendlog_load."
        )
    return found


async def load_or_create_category_ids(
    conn: AsyncConnection, categories: Table, user_id: int
) -> list[int]:
    result = await conn.execute(
        select(categories.c.id).where(categories.c[CATEGORIES_USER_COLUMN] == user_id)
    )
    ids = [row[0] for row in result]
    if ids:
        return ids

    # Подставляем только те поля из DEFAULT_CATEGORIES, которые реально есть в таблице
    available_cols = {col.name for col in categories.columns}
    rows_to_insert: list[dict[str, object]] = []
    for cat in DEFAULT_CATEGORIES:
        row: dict[str, object] = {CATEGORIES_USER_COLUMN: user_id}
        for key, value in cat.items():
            if key in available_cols:
                row[key] = value
        rows_to_insert.append(row)

    inserted = await conn.execute(
        insert(categories).returning(categories.c.id),
        rows_to_insert,
    )
    return [row[0] for row in inserted]


async def seed(engine: AsyncEngine, emails: Sequence[str]) -> None:
    metadata = MetaData()
    async with engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: metadata.reflect(
                bind=sync_conn,
                only=[USERS_TABLE, CATEGORIES_TABLE, TRANSACTIONS_TABLE],
            )
        )
        users = metadata.tables[USERS_TABLE]
        categories = metadata.tables[CATEGORIES_TABLE]
        transactions = metadata.tables[TRANSACTIONS_TABLE]

        check_schema(transactions)

        user_ids = await load_user_ids(conn, users, emails)
        plan: list[tuple[int, list[int], int]] = []
        for index, email in enumerate(emails):
            user_id = user_ids[email]
            category_ids = await load_or_create_category_ids(conn, categories, user_id)
            count = MAIN_COUNT if index == 0 else NOISE_COUNT
            plan.append((user_id, category_ids, count))

    rng = random.Random(SEED)
    date_column = transactions.c[COLUMNS["date"]]
    started = time.perf_counter()

    async with engine.begin() as conn:
        await conn.execute(
            delete(transactions).where(
                transactions.c[COLUMNS["user"]].in_([item[0] for item in plan])
            )
        )

    for user_id, category_ids, count in plan:
        inserted = 0
        while inserted < count:
            batch = min(BATCH_SIZE, count - inserted)
            rows = make_rows(rng, user_id, category_ids, batch, date_column)
            async with engine.begin() as conn:
                await conn.execute(insert(transactions), rows)
            inserted += batch

    elapsed = time.perf_counter() - started
    total_rows = sum(item[2] for item in plan)
    print(f"Готово: вставлено {total_rows} операций за {elapsed:.2f} с")


async def main() -> None:
    emails = [
        email.strip()
        for email in os.environ.get("SEED_EMAILS", "").split(",")
        if email.strip()
    ]
    if not emails:
        sys.exit("Задай SEED_EMAILS=главный@mail,второй@mail (через запятую)")

    url = get_settings().database_url
    database = make_url(url).database  # type: ignore
    if database != ALLOWED_DB:
        sys.exit(f"Отказ: подключена БД '{database}', разрешена только '{ALLOWED_DB}'")

    engine = create_async_engine(url)  # type: ignore
    try:
        await seed(engine, emails)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
