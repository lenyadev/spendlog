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

# По умолчанию выводим список команд (аналог .DEFAULT_GOAL := help)
[private]
default:
    @just --list

# Run linter and tests
check: lint test

# Format code and auto-fix lint issues
fix:
    @printf "{{yellow}}Fixing code style and formatting...{{nc}}\n"
    uv run ruff format .
    uv run ruff check --fix .
    @printf "{{green}}Fixes applied{{nc}}\n"

# Check code style and formatting
lint:
    @printf "{{cyan}}Checking code style and formatting...{{nc}}\n"
    uv run ruff check .
    uv run ruff format --check .

# Run tests with pytest
test:
    @printf "{{cyan}}Running tests...{{nc}}\n"
    uv run pytest

# Start services in background
up:
    @printf "{{cyan}}Starting services...{{nc}}\n"
    {{dc}} up -d

# Stop and remove services
down:
    @printf "{{yellow}}Stopping and removing services...{{nc}}\n"
    {{dc}} down

# Build docker images
build:
    @printf "{{cyan}}Building images...{{nc}}\n"
    {{dc}} build

# Rebuild images and start services
rebuild: build up
    @printf "{{green}}Services rebuilt and started{{nc}}\n"

# Restart running services
restart:
    @printf "{{cyan}}Restarting services...{{nc}}\n"
    {{dc}} restart

# Follow container logs
logs:
    @printf "{{cyan}}Following logs (press Ctrl+C to stop)...{{nc}}\n"
    {{dc}} logs -f

# Stop containers and remove volumes (DB data)
[confirm("Are you sure you want to remove DB data and volumes? [y/N]")]
wipe:
    @printf "{{yellow}}Removing DB data and stopping containers...{{nc}}\n"
    {{dc}} down -v

# Full reset: wipe data, rebuild, and start
fresh: wipe rebuild
    @printf "{{green}}Project fully reset and restarted{{nc}}\n"

# Bump project version across backend, frontend, and .env.example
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
