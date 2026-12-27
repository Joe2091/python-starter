"""What a request's database session guarantees."""

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Column, ForeignKey, Integer, MetaData, Table, func, select

from app.core.errors import ConflictError
from app.db.session import SessionDep

metadata = MetaData()
probe = Table(
    "session_probe",
    metadata,
    Column("id", Integer, primary_key=True),
    # Deferred: a missing parent is only noticed when the transaction commits.
    Column(
        "parent_id",
        ForeignKey("session_probe.id", deferrable=True, initially="DEFERRED"),
    ),
)


@pytest.fixture(autouse=True)
def probe_routes(app: FastAPI) -> Iterator[None]:
    @app.post("/save")
    def save(session: SessionDep) -> None:
        session.execute(probe.insert().values(id=1))

    @app.post("/save-then-fail")
    def save_then_fail(session: SessionDep) -> None:
        session.execute(probe.insert().values(id=1))
        raise ConflictError("Changed my mind")

    @app.post("/save-orphan")
    def save_orphan(session: SessionDep) -> None:
        session.execute(probe.insert().values(id=1, parent_id=999))

    metadata.create_all(app.state.engine)
    yield
    metadata.drop_all(app.state.engine)


def count_rows(app: FastAPI) -> int:
    with app.state.engine.connect() as connection:
        return int(connection.scalar(select(func.count()).select_from(probe)))


def test_successful_request_is_committed(app: FastAPI, client: TestClient) -> None:
    assert client.post("/save").status_code == 200
    assert count_rows(app) == 1


def test_failed_request_is_rolled_back(app: FastAPI, client: TestClient) -> None:
    assert client.post("/save-then-fail").status_code == 409
    assert count_rows(app) == 0


def test_failed_commit_is_never_reported_as_success(
    app: FastAPI, client: TestClient
) -> None:
    assert client.post("/save-orphan").status_code == 500
    assert count_rows(app) == 0
