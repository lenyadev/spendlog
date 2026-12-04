# Spendlog

> **Персональный трекер расходов и месячных лимитов без лишнего визуального шума.**

Цель проекта — дать простой и быстрый инструмент для ежедневного учёта трат, контроля месячного бюджета с помощью цветовой индикации и анализа расходов по категориям на любом устройстве.

<p align="center">
  <img src="web/static/screenshots/dashboard-dark.jpg" alt="Spendlog — Десктоп (тёмная тема)" width="49%" />
  <img src="web/static/screenshots/dashboard-light.jpg" alt="Spendlog — Десктоп (светлая тема)" width="49%" />
</p>
<p align="center">
  <img src="web/static/screenshots/mobile-dark.jpg" alt="Spendlog — Мобильная версия" width="32%" />
</p>

---

## Стек

- **Backend:** Python 3.14, FastAPI, SQLAlchemy 2 (asyncio + asyncpg), Alembic, Pydantic v2, PyJWT, pwdlib (Argon2), uv
- **База данных:** PostgreSQL 16
- **Frontend:** Svelte 5 (Runes), SvelteKit (`adapter-static`), TypeScript, Tailwind CSS v4, shadcn-svelte, Bits UI, Bun
- **Инфраструктура и качество:** Docker, Docker Compose, Nginx, pytest, Ruff, ESLint, svelte-check, GitHub Actions

---

## Запуск

### Вариант 1. Весь проект через Docker Compose (рекомендуется)

1. Клонируйте репозиторий и создайте `.env` в корне проекта:

   ```bash
   git clone https://github.com/lenyadev/spendlog
   cd spendlog
   ```

2. Заполните `.env` (минимум для локального запуска):

   ```env
   APP_NAME=Spendlog
   APP_ENV=development
   APP_VERSION=0.1.0

   POSTGRES_USER=spendlog
   POSTGRES_PASSWORD=spendlog
   POSTGRES_DB=spendlog
   DATABASE_URL=postgresql+asyncpg://spendlog:spendlog@db:5432/spendlog
   TEST_DATABASE_URL=postgresql+asyncpg://spendlog:spendlog@db:5432/spendlog_test

   SECRET_KEY=change_me_to_random_hex_string
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   REFRESH_TOKEN_EXPIRE_DAYS=14
   COOKIE_SAMESITE=lax
   COOKIE_SECURE=false

   LOG_LEVEL=INFO
   CORS_ORIGINS=http://localhost:8080,http://localhost:5173
   ```

3. Соберите и запустите контейнеры (БД, миграции Alembic, FastAPI и Nginx):

   ```bash
   docker compose up -d --build
   ```

   - Приложение: `http://localhost:8080`
   - Swagger UI: `http://localhost:8000/docs`

### Вариант 2. Локальный запуск для разработки

1. **База данных:**

   ```bash
   docker compose up -d db
   ```

2. **Бэкенд** (в `.env` укажите порт БД `5433`: `DATABASE_URL=postgresql+asyncpg://spendlog:spendlog@localhost:5433/spendlog`):

   ```bash
   uv sync
   uv run alembic upgrade head
   uv run uvicorn spendlog.main:app --reload --port 8000
   ```

3. **Клиент:**
   ```bash
   cd web
   echo "VITE_API_URL=/api" > .env
   bun install
   bun run dev
   ```
   Dev-сервер фронтенда поднимется на `http://localhost:5173`.

---

## Схема БД

```mermaid
erDiagram
    USERS ||--o{ CATEGORIES : owns
    USERS ||--o{ TRANSACTIONS : creates
    USERS ||--o{ MONTHLY_LIMITS : sets
    USERS ||--o{ REFRESH_TOKENS : holds
    CATEGORIES ||--o{ TRANSACTIONS : categorizes

    USERS {
        uuid id PK
        string email UK
        string password_hash
        timestamp created_at
    }

    CATEGORIES {
        uuid id PK
        uuid user_id FK
        string name
        string icon
        string color
        timestamp created_at
    }

    TRANSACTIONS {
        uuid id PK
        uuid user_id FK
        uuid category_id FK
        numeric amount "NUMERIC(12, 2)"
        string note
        date spent_at
        timestamp created_at
    }

    MONTHLY_LIMITS {
        uuid id PK
        uuid user_id FK
        int year
        int month
        numeric amount "NUMERIC(12, 2)"
    }

    REFRESH_TOKENS {
        uuid id PK
        uuid user_id FK
        string token_hash UK
        timestamp expires_at
        boolean revoked
    }
```

---

## API

Все эндпоинты (кроме `/health` и `/auth/*`) требуют заголовок `Authorization: Bearer <access_token>`. При работе через Nginx запросы идут с префиксом `/api`.

### Основные маршруты

| Метод              | Эндпоинт                 | Описание                                                           |
| :----------------- | :----------------------- | :----------------------------------------------------------------- |
| `GET`              | `/health`                | Проверка состояния сервиса и подключения к БД                      |
| `POST`             | `/auth/register`         | Регистрация пользователя и выдача пары токенов                     |
| `POST`             | `/auth/login`            | Вход по email/паролю, установка refresh-cookie                     |
| `POST`             | `/auth/refresh`          | Обновление access-токена с ротацией refresh-токена                 |
| `POST`             | `/auth/logout`           | Отзыв refresh-токена и очистка cookie                              |
| `GET` / `POST`     | `/categories`            | Список категорий пользователя / создание новой                     |
| `PATCH` / `DELETE` | `/categories/{id}`       | Обновление или удаление категории                                  |
| `GET` / `POST`     | `/transactions`          | Список операций (фильтры по датам, категории, поиску) / добавление |
| `PATCH` / `DELETE` | `/transactions/{id}`     | Редактирование или удаление операции                               |
| `GET` / `PUT`      | `/limits/{year}/{month}` | Получение или установка месячного лимита                           |
| `GET`              | `/reports/summary`       | Сводка и разбивка расходов по категориям за период                 |

### Примеры запросов (`curl`)

**1. Регистрация:**

```bash
curl -i -c cookies.txt -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "StrongPassword123"}'
```

**2. Создание категории:**

```bash
curl -X POST http://localhost:8080/api/categories \
  -H "Authorization: Bearer \$TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Продукты", "icon": "shopping-cart", "color": "emerald"}'
```

**3. Добавление расхода (сумма передаётся строкой):**

```bash
curl -X POST http://localhost:8080/api/transactions \
  -H "Authorization: Bearer \$TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "1450.50",
    "category_id": "<CATEGORY_UUID>",
    "spent_at": "2026-12-04",
    "note": "Ужин и продукты"
  }'
```

**4. Получение аналитики за период:**

```bash
curl -X GET "http://localhost:8080/api/reports/summary?from=2026-12-01&to=2026-12-31" \
  -H "Authorization: Bearer \$TOKEN"
```

---

## Решения

- **`NUMERIC` в БД и строки в JSON для денег:** В PostgreSQL суммы хранятся как `NUMERIC(12, 2)`, в Python обрабатываются через `Decimal`, а в API сериализуются в строки (`"1450.50"`). Это полностью исключает ошибки округления чисел с плавающей точкой (`float` / IEEE 754) при расчёте бюджетов и отчётов.
- **Access JWT + Refresh в `HttpOnly` cookie с ротацией:** Короткоживущий `access_token` хранится в памяти клиента, а `refresh_token` передаётся в `HttpOnly` cookie (недоступной для JS/XSS). При каждом `/auth/refresh` старый токен инвалидируется и выпускается новый — повторное использование украденного токена блокирует сессию.
- **Строгая изоляция данных по `user_id` (404 на чужие ресурсы):** Все запросы к БД фильтруются по `user_id` текущего пользователя. При попытке запросить, изменить или удалить чужую категорию или транзакцию API возвращает `404 Not Found` вместо `403 Forbidden`, чтобы не раскрывать сам факт существования чужих ID.
- **Отдельная тестовая база данных (`spendlog_test`):** Интеграционные тесты работают на изолированной БД с очисткой таблиц между тестами. Это гарантирует, что прогон `pytest` никогда не затронет данные локальной разработки, но при этом проверяет реальные SQL-запросы и ограничения PostgreSQL, а не моки или SQLite.

---

## Тесты и CI

### Что и как запускается локально

- **Backend (интеграционные и unit-тесты с покрытием + линтер):**
  ```bash
  uv run pytest --cov=spendlog
  uv run ruff check .
  ```
- **Frontend (проверка типов SvelteKit/TypeScript, ESLint и Prettier):**
  ```bash
  cd web && bun run verify
  ```

### CI Pipeline (`.github/workflows/`)

На каждый push и Pull Request в GitHub Actions автоматически поднимается сервисный контейнер **PostgreSQL 16**, применяются миграции Alembic и параллельно прогоняются:

1. **Backend job:** `ruff check`, `pytest --cov` на тестовой БД.
2. **Frontend job:** `svelte-kit sync`, `svelte-check`, `eslint`, `prettier --check` и тестовая сборка `bun run build`.

---

## Дальше

Планы развития из `PROJECT.md`:

- [ ] **Лимиты по отдельным категориям:** возможность задавать персональный месячный бюджет не только на весь месяц целиком, но и на конкретные категории (например, «Кафе» или «Такси»).
- [ ] **Регулярные платежи и подписки:** автоматическое создание повторяющихся списаний (аренда, интернет, сервисы) по расписанию с напоминаниями.
- [ ] **Экспорт и импорт данных:** выгрузка отчётов в CSV/Excel и импорт банковских выписок.
- [ ] **PWA и офлайн-режим:** установка на главный экран смартфона и локальная очередь операций при отсутствии сети.
