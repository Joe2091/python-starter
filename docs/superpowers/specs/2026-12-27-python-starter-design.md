# Python backend starter: design

Status: approved 2026-12-27

## Intent

A backend template to copy for each new Python project, so day one is spent on
the project's real features rather than on setup. Parts must be easy to swap or
remove, the layout clean, and the docs clear about what goes where.

## Goals

- Runs with no external services; one command to rename, one to run.
- A feature is one folder: add by copying `items`, remove by deleting the folder
  and its registration line.
- Swap the database by changing a URL; swap storage without touching logic.
- Docs say what belongs in each folder and what does not.

## Non-goals

Login, background jobs and caching. They vary too much between projects; the
docs show where each would fit.

## Anti-goals

A framework on top of the framework: no plugin system, no DI container, no
abstraction without a use in the example feature.

## Approaches considered

1. **Organised by feature (chosen).** Each feature owns its routes, logic,
   storage and schemas. Easy to add and remove whole features. Costs a little
   repetition between features.
2. **Organised by layer** (`routers/`, `services/`, `models/`). Familiar, but
   adding or removing one feature touches every folder.
3. **Generator (Cookiecutter/Copier) with yes/no options.** Most customisable,
   but the template itself is not a runnable project, so it is harder to
   maintain and test.

## Design

    src/app/
      main.py      starts the app
      core/        settings, logging, errors
      db/          database connection
      features/
        items/     example: routes, logic, storage, schemas
    tests/         mirrors src/app
    docs/          what goes where, how to add/swap/remove

- Settings come from environment variables or `.env`.
- SQLite by default; Postgres by changing the database URL.
- Feature logic depends on a storage interface, never on the database directly.
- Included: tests, linting, type checks, migrations, Docker, GitHub Actions.

## Builder's calls

FastAPI, SQLAlchemy 2 (synchronous: one driver per database, no event-loop
pitfalls, plain tests; FastAPI runs the routes in a thread pool), Alembic,
pydantic-settings, uv, Ruff, mypy, pytest. The importable package stays `app` in every project; the rename command
changes the project name and description, so imports never need rewriting.
