# Spendlog — архитектура и технические детали

**Spendlog** — это fullstack-приложение для учёта личных финансов и контроля месячных бюджетов.

## Стек технологий и архитектура

- **Backend:** Python 3.14, FastAPI, SQLAlchemy 2.0 (asyncio + asyncpg), Alembic, Pydantic v2, PyJWT, pwdlib (Argon2), uv, PostgreSQL 16.
- **Frontend:** Svelte 5 (Runes), SvelteKit (`adapter-static`), TypeScript, Tailwind CSS v4, shadcn-svelte, Bits UI, Bun, Nginx.
- **Архитектура:** Слоистая структура бэкенда (`api/`, `schemas/`, `crud/`, `services/`, `models/`) и статическое SPA на фронтенде с проксированием через Nginx.

## Основные инженерные решения

- **Финансы:** Суммы хранятся в PostgreSQL как `NUMERIC(12, 2)`, обрабатываются в Python через `Decimal` и передаются в API строками для исключения ошибок округления.
- **Безопасность:** Короткие `access_token` в памяти клиента и `refresh_token` в `HttpOnly` cookie (`SameSite=Strict`) с ротацией и хешированием в БД. Строгая изоляция по `user_id` с возвратом `404 Not Found` вместо `403`.
- **Инфраструктура:** Разделение конфигураций Docker Compose на `dev` и `prod`, использование GitHub Container Registry (GHCR) и изолированной базы данных `spendlog_test` для интеграционных тестов.

## Схема базы данных и API

Приложение включает сущности `USERS`, `CATEGORIES`, `TRANSACTIONS`, `MONTHLY_LIMITS` и `REFRESH_TOKENS`. Эндпоинты покрывают аутентификацию, управление категориями и транзакциями, лимитами и формирование аналитических сводок.
