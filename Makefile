.PHONY: check fix test up build down restart logs

check:
	lint
	uv run pytest

fix:
	uv run ruff format .
	uv run ruff check --fix .

lint:
	uv run ruff check .
	uv run ruff format --check .

test:
	uv run pytest -v

up:
	docker compose up -d

build:
	docker compose build

down: 
	docker compose down -v

restart:
	docker compose restart

logs:
	docker compose logs -f