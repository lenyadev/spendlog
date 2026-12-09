# Загружать .env автоматически (если он есть в проекте)
set dotenv-load

# Цвета (используем встроенные ANSI-константы just)
cyan := CYAN
green := GREEN
yellow := YELLOW
red := RED
nc := NORMAL

# По умолчанию используем dev-конфиг
file := "docker-compose.dev.yml"
dc := "docker compose -f " + file

# По умолчанию выводим список команд
[private]
default:
    @just --list

# --- Локальная разработка ---

# Start backend in Docker and frontend locally (e.g. `just dev --host`)
[group('dev')]
dev *args: up (web args)

# Start frontend dev server (e.g. `just web --host`)
[group('dev')]
web *args:
    @printf "{{cyan}}Starting frontend dev server...{{nc}}\n"
    cd web && bun dev {{args}}


# --- Docker ---

# Start services in background
[group('docker')]
up:
    @printf "{{cyan}}Starting services...{{nc}}\n"
    {{dc}} up -d

# Stop and remove services
[group('docker')]
down:
    @printf "{{yellow}}Stopping and removing services...{{nc}}\n"
    {{dc}} down

# Follow container logs
[group('docker')]
logs:
    @printf "{{cyan}}Following logs (press Ctrl+C to stop)...{{nc}}\n"
    {{dc}} logs -f

# --- Качество кода и тесты ---

# Run linter and tests
[group('quality')]
check: lint test

# Format code and auto-fix lint issues
[group('quality')]
fix:
    @printf "{{yellow}}Fixing code style and formatting...{{nc}}\n"
    uv run ruff format .
    uv run ruff check --fix .
    @printf "{{green}}Fixes applied{{nc}}\n"

# Check code style and formatting
[group('quality')]
lint:
    @printf "{{cyan}}Checking code style and formatting...{{nc}}\n"
    uv run ruff check .
    uv run ruff format --check .

# Run tests with pytest
[group('quality')]
test:
    @printf "{{cyan}}Running tests...{{nc}}\n"
    uv run pytest

# --- Редкие и служебные команды (скрыты из списка) ---

# Build and preview production frontend locally
[private]
web-preview:
    cd web && bun run build && bun run preview

# Build docker images
[private]
build:
    @printf "{{cyan}}Building images...{{nc}}\n"
    {{dc}} build

# Rebuild images and start services
[private]
rebuild: build up
    @printf "{{green}}Services rebuilt and started{{nc}}\n"

# Restart running services
[private]
restart:
    @printf "{{cyan}}Restarting services...{{nc}}\n"
    {{dc}} restart

# Stop containers and remove volumes (DB data)
[private]
[confirm("Are you sure you want to remove DB data and volumes? [y/N]")]
wipe:
    @printf "{{yellow}}Removing DB data and stopping containers...{{nc}}\n"
    {{dc}} down -v

# Full reset: wipe data, rebuild, and start
[private]
fresh: wipe rebuild
    @printf "{{green}}Project fully reset and restarted{{nc}}\n"

# Bump project version across backend, frontend, and .env.example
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
