# Spendlog — трекер личных расходов и бюджетирования

Современное full-stack веб-приложение для учёта личных финансов, контроля месячных лимитов и визуальной аналитики расходов по категориям.

![Интерфейс Spendlog в тёмной теме](web/static/screenshots/dashboard-dark.jpg)

---

## О проекте

**Spendlog** помогает быстро фиксировать повседневные траты, следить за выполнением месячного бюджета в реальном времени и находить основные статьи расходов. Проект построен по принципу строгого разделения ответственности: асинхронный REST API на **FastAPI** с миграциями и автоматическими тестами на бэкенде и типобезопасный SPA-клиент на **Svelte 5 / SvelteKit** с раздачей через **Nginx** на фронтенде.

---

## Ключевые возможности

- **Контроль месячных лимитов:** установка бюджета на месяц и наглядный цветовой индикатор расхода (зелёный → янтарный → красный) с расчётом остатка.
- **Аналитика по категориям:** структура трат за выбранный период (неделя, месяц, произвольный диапазон дат) с разбивкой по категориям и быстрыми пресетами.
- **Учёт операций и категорий:** создание, редактирование, фильтрация и поиск транзакций; настраиваемые категории с иконками и стартовым набором при регистрации.
- **Безопасная аутентификация:** регистрация и вход с выдачей пары токенов (Access JWT + Refresh в `HttpOnly` cookie) и хешированием паролей через **Argon2**.
- **Адаптивный интерфейс и темы:** поддержка светлой и тёмной темы с автоматической синхронизацией с настройками ОС (включая смену времени суток) и ручным переключением.
- **End-to-End типизация API:** автоматическая генерация TypeScript-типов фронтенда напрямую из OpenAPI-схемы FastAPI (`openapi-typescript`).

---

## Стек технологий

### Backend

- **Python 3.14**, **FastAPI** — асинхронный REST API и автогенерация OpenAPI-документации.
- **PostgreSQL 16**, **SQLAlchemy 2 (asyncio)**, **asyncpg** — работа с базой данных.
- **Alembic** — управление миграциями схемы БД (автоматически применяются при старте контейнеров).
- **PyJWT**, **pwdlib (Argon2)**, **Pydantic Settings** — аутентификация, хеширование и валидация конфигурации.
- **pytest**, **pytest-asyncio**, **httpx**, **Ruff** — асинхронные тесты с покрытием и линтинг.
- **uv** — быстрое управление зависимостями и сборка.

### Frontend

- **Svelte 5 (Runes)**, **SvelteKit**, **TypeScript** — реактивный интерфейс и клиентский роутинг (`adapter-static`).
- **Tailwind CSS v4**, **shadcn-svelte**, **Bits UI**, **Lucide Icons** — дизайн-система и доступные UI-компоненты.
- **Bun**, **Vite**, **ESLint**, **Prettier** — сборка и контроль качества кода.

### Инфраструктура и деплой

- **Docker** & **Docker Compose** — многоступенчатые (multi-stage) сборки образов для бэкенда и фронтенда.
- **Nginx (Alpine)** — раздача статической сборки SvelteKit (SPA fallback) и reverse-proxy запросов `/api/*` на FastAPI.

---

## Архитектура проекта

```text
spendlog/
├── src/spendlog/           # Исходный код FastAPI-приложения (модели, роуты, сервисы, схемы)
├── migrations/             # Миграции базы данных Alembic
├── tests/                  # Интеграционные и unit-тесты (pytest)
├── web/                    # Фронтенд на Svelte 5 + SvelteKit
│   ├── src/
│   │   ├── components/     # Бизнес-компоненты (формы, прогресс-бар лимита, графики)
│   │   ├── lib/api/        # Типизированный API-клиент и сгенерированная schema.d.ts
│   │   ├── lib/stores/     # Сторы авторизации и синхронизации темы с ОС
│   │   └── routes/         # Маршруты приложения: (guest) и (protected)
│   ├── Dockerfile          # Multi-stage сборка (oven/bun -> nginx:alpine)
│   └── nginx.conf          # Конфигурация Nginx (SPA + проксирование /api)
├── Dockerfile              # Multi-stage сборка бэкенда (uv -> python:3.14-slim)
├── docker-compose.yml      # Оркестрация сервисов: db, migrate, app, web
└── pyproject.toml          # Зависимости и настройки Python-проекта
```

---

## Быстрый старт (Docker Compose)

Самый простой способ поднять весь проект целиком (PostgreSQL + миграции + FastAPI + Nginx со статикой фронтенда).

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/lenyadev/spendlog.git
cd spendlog
```

### 2. Создайте файл `.env` в корне проекта

Скопируйте шаблон или создайте `.env` со следующими переменными:

```env
APP_NAME=Spendlog
APP_ENV=development
APP_VERSION=0.1.0

POSTGRES_USER=spendlog
POSTGRES_PASSWORD=spendlog
POSTGRES_DB=spendlog
DATABASE_URL=postgresql+asyncpg://spendlog:spendlog@db:5432/spendlog
TEST_DATABASE_URL=postgresql+asyncpg://spendlog:spendlog@db:5432/spendlog_test

SECRET_KEY=replace-with-strong-random-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=14
COOKIE_SAMESITE=lax
COOKIE_SECURE=false

LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:8080,http://localhost:5173
```

> **Примечание:** для локального запуска по HTTP установите `COOKIE_SECURE=false` (для production с HTTPS используйте `COOKIE_SECURE=true` и `COOKIE_SAMESITE=strict`).

### 3. Соберите и запустите контейнеры

```bash
docker compose up -d --build
```

При запуске автоматически поднимется PostgreSQL, применятся миграции Alembic, запустится API и веб-сервер Nginx.

### 4. Откройте приложение

- **Веб-интерфейс:** [http://localhost:8080](http://localhost:8080)
- **Swagger UI (документация API):** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Healthcheck через Nginx:** `curl http://localhost:8080/api/health`

---

## Локальная разработка (без Docker для кода)

Если вы хотите запускать бэкенд и фронтенд в режиме hot-reload:

### 1. Запустите базу данных

```bash
docker compose up -d db
```

### 2. Настройте и запустите Backend

Требуется **Python 3.14+** и пакетный менеджер **[uv](https://astral.sh)**.

```bash
# Установка зависимостей
uv sync

# В .env для локального запуска укажите порт БД 5433:
# DATABASE_URL=postgresql+asyncpg://spendlog:spendlog@localhost:5433/spendlog

# Применение миграций
uv run alembic upgrade head

# Запуск сервера разработки
uv run uvicorn spendlog.main:app --reload --port 8000
```

### 3. Настройте и запустите Frontend

Требуется **[Bun](https://bun.sh)**.

```bash
cd web

# Создайте web/.env с указанием префикса API
echo "VITE_API_URL=/api" > .env

# Установка зависимостей и запуск dev-сервера
bun install
bun run dev
```

Фронтенд будет доступен по адресу [http://localhost:5173](http://localhost:5173).

---

## Тестирование и контроль качества

### Backend

```bash
# Запуск тестов с отчётом о покрытии
uv run pytest --cov=spendlog

# Проверка линтером и форматтером Ruff
uv run ruff check .
```

### Frontend

```bash
cd web

# Проверка типов Svelte и TypeScript + ESLint + Prettier
bun run verify
```

---

## Интерфейс (Светлая тема)

![Интерфейс Spendlog в светлой теме](web/static/screenshots/dashboard-light.jpg)
