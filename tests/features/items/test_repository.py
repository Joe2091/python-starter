"""Database behaviour that the API tests cannot reach."""

from uuid import uuid4

import pytest
from fastapi import FastAPI
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.features.items.repository import SqlItemRepository
from app.features.items.schemas import Item


def test_simultaneous_duplicate_names_are_a_conflict(app: FastAPI) -> None:
    """Two requests can both pass the service's check; the database decides."""
    with Session(app.state.engine) as session:
        repository = SqlItemRepository(session)
        repository.add(Item(id=uuid4(), name="Lamp", description=""))

        with pytest.raises(ConflictError):
            repository.add(Item(id=uuid4(), name="Lamp", description=""))
