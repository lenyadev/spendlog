# Загружать .env автоматически (если он есть в проекте)
set dotenv-load

dc_dev := "docker compose -p spendlog-dev -f docker-compose.dev.yml"
dc_prod := "docker compose -p spendlog-prod -f docker-compose.prod.yml"
dc_prod_local := "docker compose -p spendlog-prod -f docker-compose.prod.yml -f docker-compose.prod.local.yml"


[private]
default:
    @just --list

# --- Dev ---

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
    {{dc_prod_local}} --profile bot build --no-cache frontend
    {{dc_prod_local}} --profile bot build {{services}}
    {{dc_prod_local}} --profile bot up -d --no-build --remove-orphans {{services}}

[group('prod')]
prod-down *services:
    {{dc_prod}} --profile bot down {{services}}

[group('prod')]
prod-logs *services:
    {{dc_prod}} --profile bot logs -f {{services}}


# --- Фронтенд и API ---

[group('frontend')]
dev *args:
    cd web && bun dev {{args}}

[group('frontend')]
gen-api:
    cd web && bun run gen:api

# --- Проверки ---

[group('quality')]
check target="backend":
    just _check-{{target}}

[group('quality')]
check-all: (_check-all)

[group('quality')]
fix target="backend":
    just _fix-{{target}}

[group('quality')]
test *args:
    uv run pytest --tb=short --show-capture=no {{args}}

[private]
_check-backend:
    uv run ruff check .
    uv run ruff format --check .
    just test

[private]
_check-bot:
    cd bot && VIRTUAL_ENV= uv run ruff check .
    cd bot && VIRTUAL_ENV= uv run ruff format --check .
    cd bot && VIRTUAL_ENV= uv run pytest

[private]
_check-cli:
    cd cli && test -z "$(gofmt -l .)"
    cd cli && go vet ./...
    cd cli && go test ./...

[private]
_check-exporter:
    cd exporter && cargo fmt --check
    cd exporter && cargo clippy --all-targets -- -D warnings
    cd exporter && cargo test

[private]
_check-web:
    cd web && bun run verify

[private]
_check-all: _check-backend _check-bot _check-cli _check-exporter _check-web

[private]
_fix-backend:
    uv run ruff format .
    uv run ruff check --fix .

[private]
_fix-bot:
    cd bot && VIRTUAL_ENV= uv run ruff format .
    cd bot && VIRTUAL_ENV= uv run ruff check --fix .

[private]
_fix-cli:
    cd cli && gofmt -w .

[private]
_fix-exporter:
    cd exporter && cargo fmt

[private]
_fix-web:
    cd web && bun run fix

[private]
_fix-all: _fix-backend _fix-bot _fix-cli _fix-exporter _fix-web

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
