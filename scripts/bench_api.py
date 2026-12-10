"""Замер скорости API на нагрузочной БД.

Запуск: BENCH_EMAIL=main@example.com BENCH_PASSWORD=... just bench
"""

import os
import statistics
import sys
import time
from datetime import UTC, datetime, timedelta

import httpx

# ---------------------------------------------------------------------------
# Настройки под твоё API
# ---------------------------------------------------------------------------
BASE_URL = os.environ.get("BENCH_URL") or os.environ.get(
    "API_URL", "http://localhost:8000"
)
LOGIN_PATH = "/auth/login"
LOGIN_AS_FORM = True
LOGIN_EMAIL_FIELD = "username"
TOKEN_FIELD = "access_token"
# ---------------------------------------------------------------------------

WARMUP_RUNS = 5
MEASURED_RUNS = 50


def build_queries(category_id: int) -> list[tuple[str, str, dict]]:
    """Список замеров: название, путь, параметры запроса."""
    now = datetime.now(UTC)
    month_start_dt = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    year_ago_date = (now - timedelta(days=365)).date()
    today_date = now.date()

    return [
        (
            "Операции: текущий месяц",
            "/transactions",
            {
                "date_from": month_start_dt.isoformat(),
                "date_to": now.isoformat(),
                "limit": 50,
                "offset": 0,
            },
        ),
        (
            "Операции: глубокая страница",
            "/transactions",
            {"limit": 50, "offset": 50_000},
        ),
        (
            "Операции: фильтр по категории",
            "/transactions",
            {"category_id": category_id, "limit": 50, "offset": 0},
        ),
        (
            "Отчёт по категориям: год",
            "/reports/categories",
            {
                "date_from": year_ago_date.isoformat(),
                "date_to": today_date.isoformat(),
            },
        ),
        (
            "Месячный лимит",
            "/limits/current",
            {},
        ),
    ]


def login(client: httpx.Client, email: str, password: str) -> str:
    if LOGIN_AS_FORM:
        response = client.post(
            LOGIN_PATH, data={LOGIN_EMAIL_FIELD: email, "password": password}
        )
    else:
        response = client.post(
            LOGIN_PATH, json={LOGIN_EMAIL_FIELD: email, "password": password}
        )
    if response.status_code != 200:
        sys.exit(f"Вход не удался: {response.status_code} {response.text[:200]}")
    return response.json()[TOKEN_FIELD]


def fetch_first_category_id(client: httpx.Client) -> int:
    env_cat = os.environ.get("BENCH_CATEGORY_ID")
    if env_cat:
        return int(env_cat)
    response = client.get("/categories")
    check(response, "/categories")
    categories = response.json()
    if not categories:
        sys.exit("У пользователя нет категорий для фильтрации.")
    return categories[0]["id"]


def measure(client: httpx.Client, path: str, params: dict) -> list[float]:
    """Возвращает времена ответов в миллисекундах."""
    for _ in range(WARMUP_RUNS):
        check(client.get(path, params=params), path)

    timings = []
    for _ in range(MEASURED_RUNS):
        started = time.perf_counter()
        response = client.get(path, params=params)
        elapsed = (time.perf_counter() - started) * 1000
        check(response, path)
        timings.append(elapsed)
    return timings


def check(response: httpx.Response, path: str) -> None:
    if response.status_code != 200:
        sys.exit(
            f"{path}: код {response.status_code}, {response.text[:200]}. "
            "Проверь путь и параметры в build_queries()."
        )


def format_ms(value: float) -> str:
    """Подсвечивает медленные значения цветом
    (зеленый < 50мс, желтый < 200мс, красный >= 200мс)."""
    text = f"{value:>8.1f}"
    if value < 50:
        return f"\033[32m{text}\033[0m"
    if value < 200:
        return f"\033[33m{text}\033[0m"
    return f"\033[31m{text}\033[0m"


def main() -> None:
    email = os.environ.get("BENCH_EMAIL")
    password = os.environ.get("BENCH_PASSWORD")
    if not email or not password:
        sys.exit("Задай BENCH_EMAIL и BENCH_PASSWORD")

    with httpx.Client(base_url=BASE_URL, timeout=30) as client:
        token = login(client, email, password)
        client.headers["Authorization"] = f"Bearer {token}"
        category_id = fetch_first_category_id(client)

        w_name, w_med, w_p95, w_max = 36, 14, 10, 10
        top = f"┌{'─' * w_name}┬{'─' * w_med}┬{'─' * w_p95}┬{'─' * w_max}┐"
        sep = f"├{'─' * w_name}┼{'─' * w_med}┼{'─' * w_p95}┼{'─' * w_max}┤"
        bot = f"└{'─' * w_name}┴{'─' * w_med}┴{'─' * w_p95}┴{'─' * w_max}┘"
        hdr = (
            f"│ {'Запрос':<34} "
            f"│ {'медиана, мс':>12} "
            f"│ {'p95, мс':>8} "
            f"│ {'макс, мс':>8} │"
        )

        print(f"\n{top}\n{hdr}\n{sep}")
        for name, path, params in build_queries(category_id):
            timings = measure(client, path, params)
            median = statistics.median(timings)
            p95 = statistics.quantiles(timings, n=20)[18]
            max_t = max(timings)

            row = (
                f"│ {name:<34} "
                f"│     {format_ms(median)} "
                f"│ {format_ms(p95)} "
                f"│ {format_ms(max_t)} │"
            )
            print(row)
        print(f"{bot}\n")


if __name__ == "__main__":
    main()
