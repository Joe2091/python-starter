"""Everything that can differ between environments, read once at startup.

Each field is set by the environment variable of the same name in capitals, or
by a line in `.env`. Environment variables win.
"""

from typing import Annotated, Literal

from fastapi import Depends, Request
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "python-starter"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # repr=False keeps the password out of logs and tracebacks.
    database_url: str = Field(default="sqlite:///./app.db", repr=False)

    # Websites allowed to call this API from a browser.
    cors_origins: list[str] = []

    @field_validator("database_url")
    @classmethod
    def accept_short_postgres_scheme(cls, url: str) -> str:
        """Many hosts hand out `postgres://`, which SQLAlchemy does not accept."""
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql://", 1)
        return url


def get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


SettingsDep = Annotated[Settings, Depends(get_settings)]
"""Declare a route parameter with this type to receive the settings."""
