# Spendlog — архитектура и технические детали

**Spendlog** — self-hosted приложение для учёта личных финансов, бюджетирования и аналитики.

## Карта модулей

```mermaid
flowchart LR
    Browser([Браузер / PWA]) --> Nginx[Nginx]
    TG([Telegram]) --> Bot[Bot · Python / aiogram]
    Admin([Терминал]) --> CLI[CLI · Go / Cobra]

    Nginx --> Web[Web · SvelteKit]
    Nginx --> API[Backend · FastAPI]

    Bot --> API
    CLI -. управление .-> Docker[Docker Compose]

    API --> DB[(PostgreSQL 16)]
    API -- stdin / stdout --> Exporter[Exporter · Rust]
    Worker[Scheduler / Worker] --> DB
```

## Стек технологий

- **Backend (`src/spendlog/`):** Python 3.14, FastAPI, SQLAlchemy 2.0 (asyncio + asyncpg), Alembic, Pydantic v2, PyJWT, pwdlib (Argon2), Loguru, uv, PostgreSQL 16.
- **Frontend (`web/`):** Svelte 5 (Runes), SvelteKit (`adapter-static`), TypeScript, Tailwind CSS v4, shadcn-svelte, Bits UI, Bun, Nginx.
- **Telegram Bot (`bot/`):** Python 3.14, aiogram v3, matplotlib, httpx, uv.
- **Exporter (`exporter/`):** Rust, clap, serde, csv, rust_xlsxwriter, genpdf (встроенный шрифт Inter).
- **CLI (`cli/`):** Go, Cobra, charm.land/huh/v2.
- **Инфраструктура:** Docker Compose (`dev` и `prod`), Just, GitHub Actions, GHCR.

## Архитектура и инженерные решения

- **Слоистая структура бэкенда:** `routers/` → `services/` → `repositories/` → `models/`, работа с транзакциями БД через `UnitOfWork`, доменная логика расчёта бюджетов вынесена в `domain/`.
- **Модульный фронтенд:** код организован по доменным фичам (`#lib/features/*`) с реактивными классами состояния (`*.svelte.ts`) и общими UI-примитивами (`#lib/shared/*`).
- **Финансы:** суммы хранятся в PostgreSQL как `NUMERIC(12, 2)`, обрабатываются в Python через `Decimal` и передаются в JSON строками.
- **Безопасность:** короткий `access_token` в памяти клиента и `refresh_token` в `HttpOnly` cookie с ротацией и хешированием в БД. Строгая изоляция данных по `user_id` с возвратом `404 Not Found` при обращении к чужим записям.
- **Экспорт отчётов:** FastAPI формирует JSON-сводку и запускает Rust-бинарник `spendlog-exporter` через `stdin`/`stdout`, получая готовый CSV (с UTF-8 BOM), XLSX или PDF.
- **Telegram-бот:** привязка аккаунта одноразовым кодом (`/link`), парсинг трат и доходов из текста, графики на `matplotlib` и фоновые воскресные сводки через `worker`.

## База данных и локальная разработка

Основные таблицы: `users`, `categories`, `transactions`, `tags`, `transaction_tags`, `budget_limits`, `goals`, `recurring_payments`, `transaction_templates`, `refresh_tokens`, `telegram_links`.

Основные команды в `justfile`:
- `just up` — запуск dev-окружения в Docker.
- `just gen-api` — генерация TypeScript-типов из OpenAPI-схемы бэкенда.
- `just check-all` — запуск линтеров, проверок типов и тестов по всем модулям (Backend, Bot, CLI, Exporter, Web).
