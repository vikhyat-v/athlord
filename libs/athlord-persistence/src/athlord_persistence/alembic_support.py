"""Helpers that keep every service's ``migrations/env.py`` tiny and identical.

Centralizing the Alembic offline/online run logic means each service only has to supply its
metadata and connection URL; the migration wiring itself is written and tested once here.
"""

from __future__ import annotations

from alembic import context
from sqlalchemy import MetaData, create_engine, pool


def run_migrations(target_metadata: MetaData, url: str, *, version_table: str) -> None:
    """Run Alembic migrations in either offline or online mode.

    Args:
        target_metadata: The service's ``Base.metadata`` (drives autogenerate).
        url: Synchronous SQLAlchemy connection URL.
        version_table: Per-service Alembic version table name so services sharing a database
            never clobber each other's migration history.
    """
    schema = target_metadata.schema

    if context.is_offline_mode():
        context.configure(
            url=url,
            target_metadata=target_metadata,
            literal_binds=True,
            dialect_opts={"paramstyle": "named"},
            version_table=version_table,
            version_table_schema=schema,
            include_schemas=True,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()
        return

    engine = create_engine(url, poolclass=pool.NullPool, future=True)
    with engine.connect() as connection:
        if schema:
            from sqlalchemy import schema as sa_schema

            connection.execute(sa_schema.CreateSchema(schema, if_not_exists=True))
            connection.commit()
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table=version_table,
            version_table_schema=schema,
            include_schemas=True,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()
