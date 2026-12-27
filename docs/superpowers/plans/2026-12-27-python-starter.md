# Python Backend Starter Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A runnable FastAPI template that can be renamed, extended and trimmed with documented, verified steps.

**Architecture:** `create_app(settings)` builds one app with its engine on `app.state`; no module-level globals. Features are folders registered in `features/registry.py`. Services depend on a repository `Protocol`; `dependencies.py` picks the implementation.

**Tech Stack:** Python 3.13, FastAPI, SQLAlchemy 2.1, psycopg 3, Alembic, pydantic-settings, uv, Ruff, mypy, pytest.

**Spec:** `docs/superpowers/specs/2026-12-27-python-starter-design.md`

## Global Constraints

- Runs with no external services: default `DATABASE_URL` is `sqlite:///./app.db`.
- Importable package is always `app`; `requires-python = ">=3.13"`.
- `service.py` imports neither SQLAlchemy nor FastAPI.
- Every error body is `{"detail": ...}`, as FastAPI already does.
- No login, background jobs or caching.
- Every command and recipe in the docs has been run.

## Review Focus

- `postgres://` URLs, as handed out by many hosts, work (Task 1).
- Blank or whitespace-only names give 422, and duplicates 409, not 500 (Task 2).
- A failed request leaves nothing half-saved; a 201 means it is committed (Tasks 1, 2).
- The developer's own `.env` does not change test results (Task 1).
- Renaming twice, or with quotes or emoji in the description, leaves valid TOML (Task 4).

### Task 1: Core app, settings, database session

**Files:** `pyproject.toml`, `.python-version`, `.gitignore`, `.env.example`, `src/app/{main,core/settings,core/logging,core/errors,db/base,db/session,features/registry}.py`, `tests/conftest.py`, `tests/test_main.py`, `tests/core/*`, `tests/db/test_session.py`

**Interfaces (produces):**
- `Settings(app_name, log_level, database_url, cors_origins)`, `SettingsDep`
- `configure_logging(level: str) -> None`
- `AppError(message)` with `status_code`; `NotFoundError` 404; `ConflictError` 409; `register_error_handlers(app)`
- `Base`; `build_engine(url: str) -> Engine`; `SessionDep` (commits before the response, rolls back on error)
- `ROUTERS: list[APIRouter]`, mounted under `/api`; `create_app(settings: Settings | None = None) -> FastAPI`
- Fixtures `settings`, `app`, `client`

- [ ] Tests first: `/health` is 200 with `status: ok`; `postgres://u:p@h/d` becomes `postgresql://u:p@h/d`; password absent from `repr(settings)`; `NotFoundError("x")` gives 404 `{"detail": "x"}`; unexpected errors give 500 `{"detail": "Internal server error"}` without the message; session commits on success, rolls back on error; SQLite enforces foreign keys
- [ ] Watch them fail, implement, watch them pass, commit

### Task 2: Example feature `items`

**Files:** `src/app/features/items/{schemas,models,repository,service,dependencies,router}.py`, `tests/features/items/{test_service,test_api}.py`

**Interfaces (produces):**
- `ItemInput(name: 1..100 stripped, description: str <=1000 = "")`, `Item(id: UUID, name, description)`
- `ItemRepository` Protocol: `list(limit, offset) -> list[Item]`, `get(id) -> Item | None`, `get_by_name(name) -> Item | None`, `add(item)`, `update(item)`, `delete(id)`; `SqlItemRepository(session)`
- `ItemService(repository)`: `list_items`, `get_item`, `create_item`, `replace_item`, `delete_item`; rule: names are unique
- Routes at `/api/items`: GET list, POST 201, GET/PUT/DELETE by id (DELETE 204)

- [ ] Service tests against an in-memory repository (proves storage is swappable); API tests through the real database, including 404, 409, 422 and paging
- [ ] Watch them fail, implement, watch them pass, commit

### Task 3: Migrations

**Files:** `[tool.alembic]` in `pyproject.toml`, `migrations/{env.py,script.py.mako,versions/*}`, `tests/db/test_migrations.py`

- [ ] Test: `upgrade head` then `check` finds no difference from the models; `downgrade base` works
- [ ] Watch it fail, implement with the URL from `Settings`, watch it pass, commit

### Task 4: Rename command

**Files:** `scripts/rename.py`, `tests/scripts/test_rename.py`

**Interfaces:** `rename(root: Path, name: str, description: str | None) -> None`; CLI `uv run python scripts/rename.py NAME [--description TEXT]`, which then runs `uv lock`

- [ ] Tests: updates pyproject, settings default and README title; twice in a row works; quotes and emoji stay valid TOML; `My Project` is rejected with nothing changed
- [ ] Watch them fail, implement, watch them pass, commit

### Task 5: Tooling

**Files:** `Makefile`, `Dockerfile`, `.dockerignore`, `compose.yaml`, `.github/workflows/ci.yml`

- [ ] `make check` runs format check, lint, types, tests; compose runs Postgres, then migrations, then the API; CI runs checks on SQLite and Postgres and builds the image
- [ ] Run each for real, commit

### Task 6: Documentation

**Files:** `README.md`, `docs/structure.md`, `docs/recipes.md`

- [ ] Write; then follow each recipe literally in a scratch copy (rename, add by copying, remove `items`, swap storage) and fix what does not work
- [ ] Remove `docs/superpowers/` so copies of the template do not inherit its planning notes (kept in git history); commit and push
