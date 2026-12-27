"""Fixtures shared by every test."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.settings import Settings
from app.db.base import Base
from app.main import create_app


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    """Settings for tests: ignores your `.env` and uses a throwaway database.

    Set TEST_DATABASE_URL to run the same tests against another database. Its
    tables are dropped afterwards, so never point it at one you care about.
    """
    sqlite_url = f"sqlite:///{tmp_path / 'test.db'}"
    return Settings(
        _env_file=None,
        app_name="test-app",
        database_url=os.getenv("TEST_DATABASE_URL", sqlite_url),
        cors_origins=["https://frontend.example"],
    )


@pytest.fixture
def app(settings: Settings) -> Iterator[FastAPI]:
    """The real app, with every table created in an empty database."""
    app = create_app(settings)
    Base.metadata.create_all(app.state.engine)
    yield app
    Base.metadata.drop_all(app.state.engine)
    app.state.engine.dispose()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """An HTTP client for the app. Server errors come back as 500 responses."""
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client
