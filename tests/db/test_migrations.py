"""Guards against changing a table and forgetting the migration."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.core.settings import Settings
from app.db.base import Base
from app.db.session import build_engine

PROJECT_ROOT = Path(__file__).parents[2]


def test_migrations_match_the_models(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", settings.database_url)
    config = Config(toml_file=PROJECT_ROOT / "pyproject.toml")

    command.upgrade(config, "head")
    command.check(config)  # raises if a model has changes no migration covers
    command.downgrade(config, "base")

    engine = build_engine(settings.database_url)
    remaining = set(inspect(engine).get_table_names())
    engine.dispose()
    assert remaining.isdisjoint(Base.metadata.tables)
