"""The rules of this feature. Knows nothing about HTTP or the database."""

from uuid import UUID, uuid4

from app.core.errors import ConflictError, NotFoundError
from app.features.items.repository import ItemRepository
from app.features.items.schemas import Item, ItemInput


class ItemService:
    def __init__(self, repository: ItemRepository) -> None:
        self._repository = repository

    def list_items(self, limit: int, offset: int) -> list[Item]:
        return self._repository.list_items(limit=limit, offset=offset)

    def get_item(self, item_id: UUID) -> Item:
        item = self._repository.get(item_id)
        if item is None:
            raise NotFoundError(f"No item with id {item_id}")
        return item

    def create_item(self, data: ItemInput) -> Item:
        self._require_unused_name(data.name)
        item = Item(id=uuid4(), **data.model_dump())
        self._repository.add(item)
        return item

    def replace_item(self, item_id: UUID, data: ItemInput) -> Item:
        current = self.get_item(item_id)
        if data.name != current.name:
            self._require_unused_name(data.name)
        item = Item(id=item_id, **data.model_dump())
        self._repository.update(item)
        return item

    def delete_item(self, item_id: UUID) -> None:
        self.get_item(item_id)
        self._repository.delete(item_id)

    def _require_unused_name(self, name: str) -> None:
        if self._repository.get_by_name(name):
            raise ConflictError(f"An item named '{name}' already exists")
