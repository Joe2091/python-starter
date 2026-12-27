"""Tells Alembic which database to change and which tables should exist.

You should not need to edit this file.
"""

from alembic import context
from sqlalchemy import create_engine

import app.features.registry  # noqa: F401  (importing features registers tables)
from app.core.logging import configure_logging
from app.core.settings import Settings
from app.db.base import Base

settings = Settings()
configure_logging(settings.log_level)

engine = create_engine(settings.database_url)

with engine.connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        # SQLite cannot alter most columns, so Alembic rebuilds the table instead.
        render_as_batch=connection.dialect.name == "sqlite",
    )
    with context.begin_transaction():
        context.run_migrations()

engine.dispose()
