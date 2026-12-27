"""The business rules, tested without a web server or a database."""

from uuid import UUID, uuid4

import pytest

from app.core.errors import ConflictError, NotFoundError
from app.features.items.schemas import Item, ItemInput
from app.features.items.service import ItemService


class InMemoryItemRepository:
    """Stands in for the database: anything with these methods will do."""

    def __init__(self) -> None:
        self.items: dict[UUID, Item] = {}

    def list_items(self, limit: int, offset: int) -> list[Item]:
        items = sorted(self.items.values(), key=lambda item: item.name)
        return items[offset : offset + limit]

    def get(self, item_id: UUID) -> Item | None:
        return self.items.get(item_id)

    def get_by_name(self, name: str) -> Item | None:
        return next((i for i in self.items.values() if i.name == name), None)

    def add(self, item: Item) -> None:
        self.items[item.id] = item

    def update(self, item: Item) -> None:
        self.items[item.id] = item

    def delete(self, item_id: UUID) -> None:
        del self.items[item_id]


@pytest.fixture
def service() -> ItemService:
    return ItemService(InMemoryItemRepository())


def test_created_item_can_be_fetched(service: ItemService) -> None:
    created = service.create_item(ItemInput(name="Lamp", description="Bright"))

    assert (created.name, created.description) == ("Lamp", "Bright")
    assert service.get_item(created.id) == created


def test_two_items_cannot_share_a_name(service: ItemService) -> None:
    service.create_item(ItemInput(name="Lamp"))

    with pytest.raises(ConflictError, match="Lamp"):
        service.create_item(ItemInput(name="Lamp"))


def test_replacing_an_item_can_keep_its_name(service: ItemService) -> None:
    item = service.create_item(ItemInput(name="Lamp"))

    service.replace_item(item.id, ItemInput(name="Lamp", description="Dim"))

    assert service.get_item(item.id).description == "Dim"


def test_replacing_an_item_cannot_take_another_name(service: ItemService) -> None:
    service.create_item(ItemInput(name="Lamp"))
    desk = service.create_item(ItemInput(name="Desk"))

    with pytest.raises(ConflictError):
        service.replace_item(desk.id, ItemInput(name="Lamp"))

    assert service.get_item(desk.id).name == "Desk"


def test_deleted_item_is_gone(service: ItemService) -> None:
    item = service.create_item(ItemInput(name="Lamp"))

    service.delete_item(item.id)

    assert service.list_items(limit=10, offset=0) == []


def test_missing_items_raise_not_found(service: ItemService) -> None:
    with pytest.raises(NotFoundError):
        service.get_item(uuid4())
    with pytest.raises(NotFoundError):
        service.replace_item(uuid4(), ItemInput(name="Lamp"))
    with pytest.raises(NotFoundError):
        service.delete_item(uuid4())
