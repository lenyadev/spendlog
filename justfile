# Загружать .env автоматически (если он есть в проекте)
set dotenv-load

dc_dev := "docker compose -p spendlog-dev -f docker-compose.dev.yml"
dc_prod := "docker compose -p spendlog-prod -f docker-compose.prod.yml"

[private]
default:
    @just --list

# --- Dev ---

[group('dev')]
dev *args:
    cd web && bun dev {{args}}

[group('dev')]
up *services:
    {{dc_dev}} --profile bot up -d --build --remove-orphans {{ if services == "" { "db migrate backend worker" } else { services } }}

[group('dev')]
down *services:
    {{dc_dev}} --profile bot down {{services}}

[group('dev')]
logs *services:
    {{dc_dev}} --profile bot logs -f {{services}}


# --- Prod ---

[group('prod')]
prod-local *services:
    {{dc_prod}} --profile bot build --no-cache frontend
    {{dc_prod}} --profile bot up -d --build --remove-orphans {{services}}

[group('prod')]
prod-down *services:
    {{dc_prod}} --profile bot down {{services}}

[group('prod')]
prod-logs *services:
    {{dc_prod}} --profile bot logs -f {{services}}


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
check: check-bot check-cli check-exporter && test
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
    cd cli && gofmt -w .
    cd exporter && cargo fmt

[group('quality')]
test *args:
    uv run pytest --tb=short --show-capture=no {{args}}

[private]
check-bot:
    cd bot && VIRTUAL_ENV= uv run ruff check .
    cd bot && VIRTUAL_ENV= uv run ruff format --check .
    cd bot && VIRTUAL_ENV= uv run pytest

[private]
check-cli:
    cd cli && test -z "$(gofmt -l .)"
    cd cli && go vet ./...
    cd cli && go test ./...

[private]
check-exporter:
    cd exporter && cargo fmt --check
    cd exporter && cargo clippy --all-targets -- -D warnings
    cd exporter && cargo test

# --- CLI ---

[group('cli')]
cli-build:
    cd cli && CGO_ENABLED=0 go build -ldflags="-s -w" -o spendlog .

# --- Exporter ---

[group('exporter')]
exporter-build:
    cd exporter && cargo build --release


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
