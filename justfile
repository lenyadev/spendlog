# Загружать .env автоматически (если он есть в проекте)
set dotenv-load

# Цвета (используем встроенные ANSI-константы just)
cyan := CYAN
green := GREEN
yellow := YELLOW
red := RED
nc := NORMAL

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
    docker compose up -d

# Stop and remove services
down:
    @printf "{{yellow}}Stopping and removing services...{{nc}}\n"
    docker compose down

# Build docker images
build:
    @printf "{{cyan}}Building images...{{nc}}\n"
    docker compose build

# Rebuild images and start services
rebuild: build up
    @printf "{{green}}Services rebuilt and started{{nc}}\n"

# Restart running services
restart:
    @printf "{{cyan}}Restarting services...{{nc}}\n"
    docker compose restart

# Follow container logs
logs:
    @printf "{{cyan}}Following logs (press Ctrl+C to stop)...{{nc}}\n"
    docker compose logs -f

# Stop containers and remove volumes (DB data)
[confirm("Are you sure you want to remove DB data and volumes? [y/N]")]
wipe:
    @printf "{{yellow}}Removing DB data and stopping containers{{nc}}\n"
    docker compose down -v

# Full reset: wipe data, rebuild, and start
fresh: wipe rebuild
    @printf "{{green}}Project fully reset and restarted{{nc}}\n"
