.PHONY: check fix lint test up build down restart logs rebuild fresh

# Colors
CYAN := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
NC := \033[0m


check: lint test

fix:
	@printf "$(YELLOW)Fixing code style and formatting...$(NC)\n"
	uv run ruff format .
	uv run ruff check --fix .
	@printf "$(GREEN)Fixes applied$(NC)\n"

lint:
	@printf "$(CYAN)Checking code style and formatting...$(NC)\n"
	uv run ruff check .
	uv run ruff format --check .

test:
	@printf "$(CYAN)Running tests...$(NC)\n"
	uv run pytest

up:
	@printf "$(CYAN)Starting services...$(NC)\n"
	docker compose up -d

build:
	@printf "$(CYAN)Building images...$(NC)\n"
	docker compose build

down:
	@printf "$(YELLOW)Stopping and removing services...$(NC)\n"
	docker compose down

restart:
	@printf "$(CYAN)Restarting services...$(NC)\n"
	docker compose restart

logs:
	@printf "$(CYAN)Following logs (press Ctrl+C to stop)...$(NC)\n"
	docker compose logs -f

rebuild: build up
	@printf "$(GREEN)Services rebuilt and started$(NC)\n"

wipe:
	@printf "$(YELLOW)Removing DB data and stopping containers"
	docker compose down -v

fresh: wipe rebuild
	@printf "$(GREEN)Project fully reset and restarted$(NC)\n"
