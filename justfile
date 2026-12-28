# Загружать .env автоматически (если он есть в проекте)
set dotenv-load

# Цвета (используем встроенные ANSI-константы just)
cyan := CYAN
green := GREEN
yellow := YELLOW
red := RED
nc := NORMAL

# Compose-конфиги
dc_dev := "docker compose -p spendlog-dev -f docker-compose.dev.yml"
dc_prod := "docker compose -p spendlog-prod -f docker-compose.prod.yml"

# Бенчмарки
load_database_url := env_var_or_default("LOAD_DATABASE_URL", "postgresql+asyncpg://" + env_var("POSTGRES_USER") + ":" + env_var("POSTGRES_PASSWORD") + "@localhost:5432/spendlog_load")
load_port := "8001"
load_api_url := "http://localhost:" + load_port
bench_password := "benchpassword123"

# По умолчанию выводим список команд
[private]
default:
    @just --list

# --- Локальная разработка (Dev) ---

# Start backend in Docker and frontend locally (e.g. `just dev --host`)
[group('dev')]
dev *args: up (web args)

# Start frontend dev server (e.g. `just web --host`)
[group('dev')]
web *args:
    @printf "{{cyan}}Starting frontend dev server...{{nc}}\n"
    cd web && bun dev {{args}}

# Start dev services in background
[group('dev')]
up:
    @printf "{{cyan}}Starting dev services...{{nc}}\n"
    {{dc_dev}} up -d --remove-orphans

# Stop and remove dev services
[group('dev')]
down:
    @printf "{{yellow}}Stopping dev services...{{nc}}\n"
    {{dc_dev}} down

# Follow dev container logs
[group('dev')]
logs *services:
    @printf "{{cyan}}Following dev logs (press Ctrl+C to stop)...{{nc}}\n"
    {{dc_dev}} logs -f {{services}}

[group('dev')]
exec service *args="bash":
    {{dc_dev}} exec {{service}} {{args}}

# --- Продакшн-режим (Prod) ---

# Start prod stack from registry images (always pulls fresh images)
[group('prod')]
prod: down
    @printf "{{cyan}}Pulling and starting production stack...{{nc}}\n"
    {{dc_prod}} pull
    {{dc_prod}} up -d
    @printf "{{green}}Prod is running at http://localhost:8080{{nc}}\n"

# Build local images and test prod stack before pushing
[group('prod')]
prod-local:
    @printf "{{cyan}}Building and starting local production stack...{{nc}}\n"
    {{dc_prod}} build --no-cache frontend
    {{dc_prod}} up -d --build
    @printf "{{green}}Local prod is running at http://localhost:8080{{nc}}\n"

# Stop prod services
[group('prod')]
prod-down:
    @printf "{{yellow}}Stopping production stack...{{nc}}\n"
    {{dc_prod}} down

# Follow prod container logs
[group('prod')]
prod-logs *services:
    @printf "{{cyan}}Following prod logs (press Ctrl+C to stop)...{{nc}}\n"
    {{dc_prod}} logs -f {{services}}

# --- Фронтенд и API ---

# Regenerate TypeScript API schema from running backend
[group('frontend')]
gen-api:
    @printf "{{cyan}}Generating API types...{{nc}}\n"
    cd web && bun run gen:api

# Run frontend checks (svelte-check, eslint, prettier)
[group('frontend')]
web-check:
    @printf "{{cyan}}Verifying frontend...{{nc}}\n"
    cd web && bun run verify

# Auto-fix frontend lint and formatting
[group('frontend')]
web-fix:
    @printf "{{yellow}}Formatting and fixing frontend...{{nc}}\n"
    cd web && bun run fix

# --- Качество кода и тесты ---

# Run backend linter and tests
[group('quality')]
check: lint test

# Run ALL checks across backend and frontend
[group('quality')]
check-all: check web-check

# Format backend code and auto-fix lint issues
[group('quality')]
fix:
    @printf "{{yellow}}Fixing backend style and formatting...{{nc}}\n"
    uv run ruff format .
    uv run ruff check --fix .
    @printf "{{green}}Fixes applied{{nc}}\n"

# Check backend code style and formatting
[group('quality')]
lint:
    @printf "{{cyan}}Checking backend style and formatting...{{nc}}\n"
    uv run ruff check .
    uv run ruff format --check .

# Run backend tests with pytest
[group('quality')]
test *args:
    @printf "{{cyan}}Running backend tests...{{nc}}\n"
    uv run pytest --tb=short --show-capture=no {{args}}

[group('quality')]
test-unit *args:
    @printf "{{cyan}}Running unit tests...{{nc}}\n"
    uv run pytest tests/unit --tb=short --show-capture=no {{args}}

[group('quality')]
cov *args:
    @printf "{{cyan}}Checking test coverage...{{nc}}\n"
    uv run pytest --tb=short --show-capture=no --cov=spendlog {{args}}

[group('quality')]
loc:
    @printf "{{cyan}}Generating scc report...{{nc}}\n"
    scc --exclude-dir .venv,node_modules,.svelte-kit,migrations,htmlcov  --report=/tmp/scc-report.html -i py,ts,svelte,sql

# --- Бенчмарки ---

# Full benchmark cycle: recreate DB -> start load API -> seed -> bench
[group('bench')]
bench-full emails="main@example.com,n1@example.com,n2@example.com": prep-load
    #!/usr/bin/env bash
    set -euo pipefail
    LOG_FILE="/tmp/spendlog_bench.log"
    DATABASE_URL="{{load_database_url}}" uv run uvicorn spendlog.main:app --port {{load_port}} --log-level error >"$LOG_FILE" 2>&1 &
    SERVER_PID=$!
    trap "kill $SERVER_PID 2>/dev/null || true" EXIT

    for i in {1..30}; do
        if curl -sf "{{load_api_url}}/health" >/dev/null; then break; fi
        if ! kill -0 $SERVER_PID 2>/dev/null; then
            cat "$LOG_FILE"
            exit 1
        fi
        sleep 0.3
    done

    MAIN_EMAIL=$(echo "{{emails}}" | cut -d',' -f1)
    BENCH_PASSWORD="{{bench_password}}" just seed-load "{{emails}}"
    just bench "$MAIN_EMAIL"

[private]
prep-load:
    @printf "{{cyan}}Recreating spendlog_load database...{{nc}}\n"
    @{{dc_dev}} exec db psql -q -U "$POSTGRES_USER" -d postgres -c "DROP DATABASE IF EXISTS spendlog_load;"
    @{{dc_dev}} exec db psql -q -U "$POSTGRES_USER" -d postgres -c "CREATE DATABASE spendlog_load;"
    @printf "{{cyan}}Applying migrations to spendlog_load...{{nc}}\n"
    @DATABASE_URL={{load_database_url}} uv run alembic upgrade head >/dev/null
    @printf "{{green}}Load database is ready{{nc}}\n"

[private]
seed-load emails:
    @printf "{{cyan}}Seeding load database...{{nc}}\n"
    @DATABASE_URL={{load_database_url}} API_URL={{load_api_url}} SEED_EMAILS={{emails}} uv run python scripts/seed_load.py

[private]
bench email="main@example.com":
    @printf "{{cyan}}Benchmarking API...{{nc}}\n"
    @API_URL={{load_api_url}} BENCH_EMAIL={{email}} BENCH_PASSWORD={{bench_password}} uv run python scripts/bench_api.py

# --- Редкие и служебные команды (скрыты из списка) ---

[private]
build:
    {{dc_dev}} build

[private]
rebuild: build up

[private]
restart:
    {{dc_dev}} restart

[private]
[confirm("Are you sure you want to remove DEV DB data and volumes? [y/N]")]
wipe:
    {{dc_dev}} down -v

[private]
[confirm("Are you sure you want to remove PROD DB data and volumes? [y/N]")]
prod-wipe:
    {{dc_prod}} down -v

[private]
bump version:
    @printf "{{cyan}}Bumping version to {{version}}...{{nc}}\n"
    uv version {{version}}
    uv run python -c "import json, pathlib, re; \
        env = pathlib.Path('.env.example'); \
        env.write_text(re.sub(r'^IMAGE_TAG=.*', 'IMAGE_TAG={{version}}', env.read_text(), flags=re.M)); \
        pkg = pathlib.Path('web/package.json'); \
        data = json.loads(pkg.read_text()); \
        data['version'] = '{{version}}'; \
        pkg.write_text(json.dumps(data, indent=2) + '\n')"
    @printf "{{green}}Version bumped to {{version}}{{nc}}\n"

# Show current project version across files
version:
    @printf "backend:  {{cyan}}$(uv version --short){{nc}}\n"
    @printf "frontend: {{cyan}}$(uv run python -c "import json, pathlib; print(json.loads(pathlib.Path('web/package.json').read_text())['version'])"){{nc}}\n"
