import logging

import pytest

from app.core.logging import configure_logging


def test_messages_below_the_level_are_dropped(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Hide pytest's own handlers, so the root logger is as in a fresh process.
    monkeypatch.setattr(logging.root, "handlers", [])
    original_level = logging.root.level

    try:
        configure_logging("WARNING")
        logging.getLogger("app.example").info("quiet")
        logging.getLogger("app.example").warning("loud")
    finally:
        logging.root.setLevel(original_level)

    output = capsys.readouterr().err
    assert "WARNING" in output
    assert "app.example: loud" in output
    assert "quiet" not in output
