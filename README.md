# python-starter

A Python backend starter to copy for each new project. It gives you a working
web API with a database, tests and automatic checks, laid out so that you can
add, swap or remove each part.

Built with [FastAPI](https://fastapi.tiangolo.com),
[SQLAlchemy](https://docs.sqlalchemy.org) and
[uv](https://docs.astral.sh/uv/).

## Start a new project

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It
installs Python and everything else for you.

1. Copy this repository. On GitHub, tick **Settings → Template repository**
   once, then press **Use this template** for each new project.
2. Give it a name:

   ```bash
   uv run python scripts/rename.py my-project --description "What it does"
   ```

3. Run it, then open <http://localhost:8000/docs> to try the API:

   ```bash
   make dev
   ```

4. Add your first feature, then remove the `items` example. Both are described
   in [docs/recipes.md](docs/recipes.md).

It uses a local SQLite file until you choose another database, so there is
nothing else to set up.

## Commands

`make` lists them all. Without `make` (on Windows, for example), run the command
on the right.

| Command | What it does | Without `make` |
| --- | --- | --- |
| `make dev` | Run the app, restarting when code changes | `uv run alembic upgrade head`, then `uv run uvicorn app.main:create_app --factory --reload` |
| `make check` | Everything CI checks | `uv run ruff format --check`, `uv run ruff check`, `uv run mypy`, `uv run pytest` |
| `make fix` | Format and fix automatically | `uv run ruff check --fix`, `uv run ruff format` |
| `make test` | Run the tests only | `uv run pytest` |
| `make migration m="add price"` | Record a change to the tables | `uv run alembic revision --autogenerate -m "add price"` |
| `make migrate` | Apply those changes to the database | `uv run alembic upgrade head` |
| `make docker` | Run with Postgres in Docker | `docker compose up --build` |

## Layout

```
src/app/
  main.py          builds the app
  core/            settings, logging, errors
  db/              database connection
  features/
    registry.py    the list of features that are switched on
    items/         an example feature to copy, then delete
migrations/        history of changes to the database tables
tests/             mirrors src/app
scripts/           one-off commands, such as rename
docs/              the two guides below
```

- [docs/structure.md](docs/structure.md): what goes in each folder, and what
  does not.
- [docs/recipes.md](docs/recipes.md): how to add, swap or remove a part.

## Settings

Settings come from environment variables or a `.env` file. Copy `.env.example`
to `.env` to change them on your machine. `.env` is ignored by git, so passwords
stay out of the repository.

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_NAME` | the project's name | Shown in the API docs and at `/health` |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |
| `DATABASE_URL` | `sqlite:///./app.db` | Which database to use |
| `CORS_ORIGINS` | `[]` | Websites that may call the API from a browser, such as `["https://example.com"]` |

## Deploying

The `Dockerfile` builds an image that serves the API on port 8000. Set
`DATABASE_URL`, and run `alembic upgrade head` in the same image before starting
each new version. `compose.yaml` shows both steps.
