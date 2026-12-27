"""How log messages are formatted and which ones are shown.

Elsewhere, use `logger = logging.getLogger(__name__)` and log to that.
"""

import logging


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )
