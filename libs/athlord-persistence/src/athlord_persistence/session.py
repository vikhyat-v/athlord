"""Engine and session lifecycle management.

Provides a thin :class:`Database` wrapper that owns a single SQLAlchemy ``Engine`` and hands
out transactional sessions. Kept intentionally small: repositories depend on a ``Session``,
not on this class, so the persistence mechanism stays swappable (Dependency Inversion).
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from athlord_persistence.settings import PostgresSettings


class Database:
    """Owns a SQLAlchemy engine and produces transactional sessions."""

    def __init__(self, settings: PostgresSettings, *, echo: bool = False) -> None:
        """Create the engine and session factory from connection settings.

        Args:
            settings: PostgreSQL connection configuration.
            echo: When ``True``, log all emitted SQL (development/debugging only).
        """
        self._engine: Engine = create_engine(
            settings.sync_url,
            pool_size=settings.pool_size,
            max_overflow=settings.max_overflow,
            pool_pre_ping=True,
            echo=echo,
            future=True,
        )
        self._session_factory = sessionmaker(
            bind=self._engine, expire_on_commit=False, class_=Session
        )

    @property
    def engine(self) -> Engine:
        """The underlying SQLAlchemy engine (used by Alembic and health checks)."""
        return self._engine

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Yield a session bound to a transaction, committing on success.

        Rolls back and re-raises on any exception, then always closes the session. This is the
        unit-of-work boundary; a domain state change and its outbox event commit atomically
        within one ``with db.session()`` block.

        Yields:
            An open :class:`sqlalchemy.orm.Session`.
        """
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def dispose(self) -> None:
        """Dispose of the engine's connection pool (call on service shutdown)."""
        self._engine.dispose()
