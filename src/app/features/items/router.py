"""The feature's URLs. Each route hands over to the service and returns."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status

from app.features.items.dependencies import ItemServiceDep
from app.features.items.schemas import Item, ItemInput

router = APIRouter(prefix="/items", tags=["items"])


@router.get("")
def list_items(
    service: ItemServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
) -> list[Item]:
    return service.list_items(limit=limit, offset=offset)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_item(data: ItemInput, service: ItemServiceDep) -> Item:
    return service.create_item(data)


@router.get("/{item_id}")
def get_item(item_id: UUID, service: ItemServiceDep) -> Item:
    return service.get_item(item_id)


@router.put("/{item_id}")
def replace_item(item_id: UUID, data: ItemInput, service: ItemServiceDep) -> Item:
    return service.replace_item(item_id, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: UUID, service: ItemServiceDep) -> None:
    service.delete_item(item_id)
