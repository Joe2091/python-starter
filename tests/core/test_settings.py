from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.settings import Settings


@pytest.fixture(autouse=True)
def clean_environment(
    environment: None, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Undo the shared test settings, and keep your own `.env` out of reach."""
    for name in ["APP_NAME", "LOG_LEVEL", "DATABASE_URL", "CORS_ORIGINS"]:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)


def test_defaults_need_no_configuration() -> None:
    assert Settings().database_url == "sqlite:///./app.db"


def test_values_come_from_env_file(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text(
        'LOG_LEVEL=DEBUG\nCORS_ORIGINS=["https://a.example"]\nUNRELATED=1\n'
    )

    settings = Settings()

    assert settings.log_level == "DEBUG"
    assert settings.cors_origins == ["https://a.example"]


def test_environment_wins_over_env_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".env").write_text("APP_NAME=from-file\n")
    monkeypatch.setenv("APP_NAME", "from-environment")

    assert Settings().app_name == "from-environment"


def test_short_postgres_scheme_is_accepted() -> None:
    settings = Settings(database_url="postgres://user:pass@host/name")

    assert settings.database_url == "postgresql://user:pass@host/name"


def test_database_password_is_not_shown_when_printed() -> None:
    settings = Settings(database_url="postgresql://user:s3cret@host/name")

    assert "s3cret" not in repr(settings)
    assert "s3cret" not in str(settings)


def test_unknown_log_level_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "LOUD")

    with pytest.raises(ValidationError, match="log_level"):
        Settings()
