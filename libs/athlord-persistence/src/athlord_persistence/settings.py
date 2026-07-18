"""Environment-sourced PostgreSQL connection settings shared by relational services.

Each service subclasses or instantiates :class:`PostgresSettings` to obtain a connection URL
built from 12-factor environment variables. The ``schema`` attribute names the service-owned
PostgreSQL schema, reinforcing that services never read each other's tables.
"""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PostgresSettings(BaseSettings):
    """Connection configuration for a PostgreSQL (or TimescaleDB) instance.

    Attributes:
        host: Database host.
        port: Database port.
        user: Database user.
        password: Database password.
        db: Database name.
        schema_name: The PostgreSQL schema this service owns.
        pool_size: SQLAlchemy connection-pool size.
        max_overflow: Connections allowed beyond ``pool_size`` under load.
    """

    model_config = SettingsConfigDict(env_prefix="POSTGRES_", extra="ignore")

    host: str = "localhost"
    port: int = 5432
    user: str = "athlord"
    password: str = "change-me"
    db: str = "athlord"
    schema_name: str = Field(default="public", alias="SCHEMA")
    pool_size: int = 5
    max_overflow: int = 10

    @property
    def sync_url(self) -> str:
        """SQLAlchemy URL using the synchronous ``psycopg`` (v3) driver."""
        return (
            f"postgresql+psycopg://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.db}"
        )


class TimescaleSettings(PostgresSettings):
    """Connection configuration for the TimescaleDB instance.

    TimescaleDB is PostgreSQL with the time-series extension, so it reuses the same connection
    machinery. A distinct ``TIMESCALE_`` environment prefix and separate defaults let a service
    talk to both a relational PostgreSQL *and* the time-series store without variable clashes.
    """

    model_config = SettingsConfigDict(env_prefix="TIMESCALE_", extra="ignore")

    port: int = 5433
    db: str = "athlord_ts"
