"""Schema-shape tests for the identity models (no live database required)."""

from __future__ import annotations

from identity.infrastructure.db import models
from identity.infrastructure.db.base import Base


def test_all_tables_registered_in_identity_schema() -> None:
    tables = Base.metadata.tables
    expected = {
        "identity.organizations",
        "identity.users",
        "identity.roles",
        "identity.permissions",
        "identity.role_permissions",
        "identity.user_roles",
        "identity.refresh_tokens",
    }
    assert expected == set(tables.keys())
    for table in tables.values():
        assert table.schema == "identity"


def test_user_email_is_unique_and_indexed_by_org() -> None:
    users = models.User.__table__
    assert users.columns["email"].unique is True
    assert users.columns["organization_id"].index is True


def test_refresh_token_only_stores_hash() -> None:
    cols = set(models.RefreshToken.__table__.columns.keys())
    assert "token_hash" in cols
    assert "token" not in cols  # plaintext token is never persisted


def test_user_role_association_is_composite_pk() -> None:
    pk_cols = [c.name for c in models.UserRole.__table__.primary_key.columns]
    assert pk_cols == ["user_id", "role_id"]
