"""Builds the application. Run it with `make dev`."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.errors import register_error_handlers
from app.core.logging import configure_logging
from app.core.settings import Settings, SettingsDep
from app.db.session import build_engine
from app.features.registry import ROUTERS


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Code before `yield` runs at startup, code after it at shutdown."""
    yield
    app.state.engine.dispose()


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = build_engine(settings.database_url)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)

    for router in ROUTERS:
        app.include_router(router, prefix="/api")

    @app.get("/health", tags=["health"])
    def health(settings: SettingsDep) -> dict[str, str]:
        """Whether the server is up. Does not check the database."""
        return {"status": "ok", "app": settings.app_name}

    return app
