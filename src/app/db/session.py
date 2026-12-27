"""The database connection, and the session each request works in."""

from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import Depends, Request
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session


def build_engine(url: str) -> Engine:
    # pool_pre_ping replaces connections that the database has closed.
    engine = create_engine(url, pool_pre_ping=True)

    if engine.dialect.name == "sqlite":
        # SQLite ignores foreign keys unless asked; Postgres always checks them.
        @event.listens_for(engine, "connect")
        def enforce_foreign_keys(connection: Any, _: Any) -> None:
            connection.execute("PRAGMA foreign_keys=ON")

    return engine


def get_session(request: Request) -> Iterator[Session]:
    """One transaction per request: saved on success, undone on any error."""
    with Session(request.app.state.engine) as session, session.begin():
        yield session


# scope="function" commits before the response is sent, so a caller is never
# told that something was saved when it was not.
SessionDep = Annotated[Session, Depends(get_session, scope="function")]
"""Declare a dependency parameter with this type to receive the session."""
