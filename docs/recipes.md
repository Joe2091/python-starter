# Recipes

- [Add a feature](#add-a-feature)
- [Remove a feature](#remove-a-feature)
- [Add a setting](#add-a-setting)
- [Switch to Postgres](#switch-to-postgres)
- [Swap how a feature stores data](#swap-how-a-feature-stores-data)
- [Remove the database](#remove-the-database)
- [Remove Docker or CI](#remove-docker-or-ci)
- [Where login, background jobs and caching fit](#where-login-background-jobs-and-caching-fit)

After any of these, run `make fix` to tidy up and then `make check`.

## Add a feature

This example adds `notes`.

1. Copy the example and its tests:

   ```bash
   cp -r src/app/features/items src/app/features/notes
   ```

   ```bash
   cp -r tests/features/items tests/features/notes
   ```

2. In both new folders, replace `item` with `note` and `Item` with `Note`,
   matching case.
3. Switch it on in `src/app/features/registry.py`:

   ```python
   from app.features.notes.router import router as notes_router

   ROUTERS: list[APIRouter] = [
       items_router,
       notes_router,
   ]
   ```

4. Change `schemas.py`, `models.py` and the rules in `service.py` to suit.
5. Create the table, and read the file this generates in `migrations/versions/`:

   ```bash
   make migration m="create notes table"
   ```

`make dev` applies the migration, and the feature is at `/api/notes`.

## Remove a feature

This example removes `items`.

1. Delete `src/app/features/items/` and `tests/features/items/`.
2. Delete its two lines from `src/app/features/registry.py`.
3. Remove its table:
   - **In a new project**, start the history afresh. Delete `app.db` and the
     `.py` files in `migrations/versions/`. If you have other features, run
     `make migration m="create tables"`.
   - **If a database already has data you want**, keep the history and run
     `make migration m="drop items table"`. Applying it deletes the items.

## Add a setting

1. Add a field to `Settings` in `src/app/core/settings.py`. Without a default,
   the app refuses to start until it is set, which is right for keys:

   ```python
   weather_api_key: str = Field(repr=False)
   ```

2. Add it to `.env.example`, and set the value in `.env`. A setting without a
   default also needs a test value in the `environment` fixture in
   `tests/conftest.py`.
3. Read it in a feature's `dependencies.py`, and pass the service only what it
   needs:

   ```python
   from app.core.settings import SettingsDep


   def get_weather_service(settings: SettingsDep) -> WeatherService:
       return WeatherService(api_key=settings.weather_api_key)
   ```

## Switch to Postgres

Set the address in `.env` and run `make dev`:

```
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

No code changes. This starts with empty tables; it does not copy data over from
SQLite. To run the tests on Postgres too, give them an empty database of their
own, because they delete their tables afterwards:

```bash
TEST_DATABASE_URL=postgresql://user:password@localhost:5432/test uv run pytest
```

For other databases that SQLAlchemy supports, also add the driver, for example
`uv add pymysql` and a URL starting with `mysql+pymysql://`.

## Swap how a feature stores data

The service accepts anything that has the methods listed in `ItemRepository`.

1. Write a class with those methods, for example `FileItemRepository`, in the
   feature's `repository.py`. `InMemoryItemRepository` in
   `tests/features/items/test_service.py` shows the shape. Yours is created anew
   for each request, so it must keep its data somewhere that lasts, such as a
   file or another service.
2. Return it in `dependencies.py`:

   ```python
   def get_item_service() -> ItemService:
       return ItemService(FileItemRepository())
   ```

`router.py`, `service.py` and `schemas.py` stay as they are.

## Remove the database

For a project that stores nothing. First [remove `items`](#remove-a-feature),
or swap its storage and delete its `models.py`, `SqlItemRepository` and
`test_repository.py`. Then:

1. Delete `src/app/db/`, `tests/db/` and `migrations/`.
2. In `src/app/main.py`, delete the `build_engine` import, the
   `app.state.engine = ...` line, the `lifespan` function with its imports, and
   `lifespan=lifespan`.
3. In `src/app/core/settings.py`, delete `database_url` and its validator. Delete
   the tests that mention it in `tests/core/test_settings.py`.
4. In `tests/conftest.py`, delete the lines about `database_url` and `Base`, and
   have the `app` fixture `return create_app(settings)`.
5. In `pyproject.toml`, delete the `[tool.alembic]` sections and `"migrations"`
   under `[tool.mypy]`. Then remove the libraries:

   ```bash
   uv remove sqlalchemy alembic "psycopg[binary]"
   ```

6. In `Makefile`, delete `migrate` and `migration`, and `migrate` after `dev:`.
7. In `Dockerfile` and `.dockerignore`, delete the lines about migrations. In
   `compose.yaml`, keep only the `api` service. In `ci.yml`, delete `services`
   and the Postgres step.

## Remove Docker or CI

Nothing depends on these, so just delete the files:

- **Docker:** `Dockerfile`, `.dockerignore`, `compose.yaml`, the `docker` command
  in `Makefile` and the `docker` job in `ci.yml`.
- **CI:** `.github/workflows/ci.yml`.

## Where login, background jobs and caching fit

These are left out because the right choice depends on the project.

- **Login:** a `features/auth/` folder for users and tokens. Give it a
  `CurrentUserDep` in its `dependencies.py`, built like `SettingsDep`, and add
  that to any route that needs a logged-in user.
- **Background jobs:** a `src/app/worker.py` beside `main.py` that starts the job
  library. Each job builds a service and calls it, as a route does, so rules stay
  in `service.py`.
- **Caching:** a repository that wraps another one, checking the cache before
  calling it. Switch it on in the feature's `dependencies.py`.
