"""How items are stored.

ItemRepository says what the service needs from storage. SqlItemRepository does
it with the database. Only this file and models.py know that SQL is involved.
"""

from typing import Protocol
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.features.items.models import ItemRow
from app.features.items.schemas import Item


class ItemRepository(Protocol):
    def list_items(self, limit: int, offset: int) -> list[Item]: ...

    def get(self, item_id: UUID) -> Item | None: ...

    def get_by_name(self, name: str) -> Item | None: ...

    def add(self, item: Item) -> None: ...

    def update(self, item: Item) -> None: ...

    def delete(self, item_id: UUID) -> None: ...


class SqlItemRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_items(self, limit: int, offset: int) -> list[Item]:
        query = select(ItemRow).order_by(ItemRow.name).limit(limit).offset(offset)
        return [Item.model_validate(row) for row in self._session.scalars(query)]

    def get(self, item_id: UUID) -> Item | None:
        row = self._session.get(ItemRow, item_id)
        return Item.model_validate(row) if row else None

    def get_by_name(self, name: str) -> Item | None:
        row = self._session.scalar(select(ItemRow).where(ItemRow.name == name))
        return Item.model_validate(row) if row else None

    def add(self, item: Item) -> None:
        self._session.add(ItemRow(**item.model_dump()))
        try:
            self._session.flush()
        except IntegrityError as error:
            raise ConflictError("That item already exists") from error

    def update(self, item: Item) -> None:
        values = item.model_dump(exclude={"id"})
        try:
            self._session.execute(
                update(ItemRow).where(ItemRow.id == item.id).values(**values)
            )
        except IntegrityError as error:
            raise ConflictError("That item already exists") from error

    def delete(self, item_id: UUID) -> None:
        self._session.execute(delete(ItemRow).where(ItemRow.id == item_id))
