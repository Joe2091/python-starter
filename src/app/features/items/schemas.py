"""The shape of the data going in and out of this feature."""

from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

NAME_MAX_LENGTH = 100

ItemName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=NAME_MAX_LENGTH),
]


class ItemInput(BaseModel):
    """What a caller sends to create or replace an item."""

    name: ItemName
    description: str = Field(default="", max_length=1000)


class Item(BaseModel):
    """An item as the rest of the app, and the caller, sees it."""

    # Allows building an Item from a database row.
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str
