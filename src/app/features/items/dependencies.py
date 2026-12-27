"""Puts the feature together. Change the storage by changing one line here."""

from typing import Annotated

from fastapi import Depends

from app.db.session import SessionDep
from app.features.items.repository import SqlItemRepository
from app.features.items.service import ItemService


def get_item_service(session: SessionDep) -> ItemService:
    return ItemService(SqlItemRepository(session))


ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]
