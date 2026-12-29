# Загружать .env автоматически (если он есть в проекте)
set dotenv-load

dc_dev := "docker compose -p spendlog-dev -f docker-compose.dev.yml"
dc_prod := "docker compose -p spendlog-prod -f docker-compose.prod.yml"

[private]
default:
    @just --list

# --- Dev ---

[group('dev')]
dev *args: (up args) (web args)

[group('dev')]
up *args:
    {{dc_dev}} {{ if args == "bot" { "--profile bot" } else { args } }} up -d --remove-orphans

[group('dev')]
down:
    {{dc_dev}} --profile bot down

[group('dev')]
logs *services:
    {{dc_dev}} --profile bot logs -f {{services}}

[private]
web *args:
    cd web && bun dev {{ if args == "bot" { "" } else { args } }}

# --- Prod ---

[group('prod')]
prod-local:
    {{dc_prod}} build --no-cache frontend
    {{dc_prod}} up -d --build

[group('prod')]
prod-down:
    {{dc_prod}} down

[group('prod')]
prod-logs *services:
    {{dc_prod}} logs -f {{services}}

# --- Фронтенд и API ---

[group('frontend')]
gen-api:
    cd web && bun run gen:api

[group('frontend')]
web-check:
    cd web && bun run verify

[group('frontend')]
web-fix:
    cd web && bun run fix

# --- Проверки ---

[group('quality')]
check: check-bot && test
    uv run ruff check .
    uv run ruff format --check .

[group('quality')]
check-all: check web-check

[group('quality')]
fix:
    uv run ruff format .
    uv run ruff check --fix .
    cd bot && uv run ruff format .
    cd bot && uv run ruff check --fix .

[group('quality')]
test *args:
    uv run pytest --tb=short --show-capture=no {{args}}

[private]
check-bot:
    cd bot && uv run ruff check .
    cd bot && uv run ruff format --check .
    cd bot && uv run pytest

# --- Релиз ---

[private]
bump version:
    uv version {{version}}
    uv run python -c "import json, pathlib, re; \
        env = pathlib.Path('.env.example'); \
        env.write_text(re.sub(r'^IMAGE_TAG=.*', 'IMAGE_TAG={{version}}', env.read_text(), flags=re.M)); \
        pkg = pathlib.Path('web/package.json'); \
        data = json.loads(pkg.read_text()); \
        data['version'] = '{{version}}'; \
        pkg.write_text(json.dumps(data, indent=2) + '\n')"
