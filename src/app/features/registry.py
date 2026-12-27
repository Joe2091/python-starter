"""The features that are switched on.

To add a feature, import its router here and list it in ROUTERS.
To remove one, delete both lines. Migrations also find tables through this file.
"""

from fastapi import APIRouter

from app.features.items.router import router as items_router

ROUTERS: list[APIRouter] = [
    items_router,
]
