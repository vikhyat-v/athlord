# athlord-persistence

Shared persistence toolkit for Athlord's relational services (PostgreSQL / TimescaleDB) built
on SQLAlchemy 2.0.

It provides code, **not** a shared schema. Each service defines its own declarative base via
`build_base(schema=...)` so its tables live in an isolated, service-owned PostgreSQL schema —
honoring the "a service owns its schema; no cross-service database access" rule from
`docs/architecture/02-bounded-contexts.md`.

## What's here

| Module | Purpose |
| ------ | ------- |
| `naming.py` | The single constraint `NAMING_CONVENTION` shared by every schema. |
| `base.py` | `build_base()` factory + `UUIDPrimaryKeyMixin` / `TimestampMixin`. |
| `settings.py` | `PostgresSettings` — 12-factor connection config with a `sync_url`. |
| `session.py` | `Database` — owns the engine and yields transactional unit-of-work sessions. |
| `outbox.py` | `OutboxEntryMixin` / `InboxEntryMixin` for the transactional outbox + idempotent inbox. |
| `alembic_support.py` | `run_migrations()` so each service's `migrations/env.py` stays tiny. |

## Usage

```python
from athlord_persistence import build_base, UUIDPrimaryKeyMixin, TimestampMixin

Base = build_base("identity")

class Organization(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "organizations"
    ...
```

Runtime imports never require Alembic; only `migrations/env.py` imports `alembic_support`.
