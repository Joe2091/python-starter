.DEFAULT_GOAL := help
.PHONY: help dev check fix test migrate migration docker

help: ## Show this list
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

dev: migrate ## Run the app, restarting when code changes
	uv run uvicorn app.main:create_app --factory --reload --reload-dir src

check: ## Everything CI checks: formatting, lint, types, tests
	uv run ruff format --check
	uv run ruff check
	uv run mypy
	uv run pytest

fix: ## Format the code and fix what can be fixed automatically
	uv run ruff check --fix
	uv run ruff format

test: ## Run the tests only
	uv run pytest

migrate: ## Bring the database up to date
	uv run alembic upgrade head

migration: migrate ## Create a migration from model changes: make migration m="add price"
	uv run alembic revision --autogenerate -m "$(or $(m),$(error Describe the change: make migration m="add price"))"

docker: ## Run the app with Postgres in Docker, as in production
	docker compose up --build
