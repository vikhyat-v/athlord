"""Schema-shape tests for the registry models (no live database required)."""

from __future__ import annotations

from registry.infrastructure.db import models
from registry.infrastructure.db.base import Base


def test_tables_split_across_registry_and_medical_schemas() -> None:
    by_schema: dict[str, set[str]] = {}
    for table in Base.metadata.tables.values():
        by_schema.setdefault(table.schema or "public", set()).add(table.name)

    assert by_schema["registry"] == {
        "teams",
        "athletes",
        "athlete_profiles",
        "matches",
        "clips",
    }
    assert by_schema["medical"] == {"medical_records", "injuries"}


def test_medical_records_reference_registry_athletes_cross_schema() -> None:
    fks = list(models.MedicalRecord.__table__.foreign_keys)
    assert len(fks) == 1
    assert fks[0].column.table.fullname == "registry.athletes"


def test_athlete_profile_history_is_time_dated() -> None:
    cols = models.AthleteProfile.__table__.columns
    assert "effective_from" in cols
    assert cols["athlete_id"].index is True


def test_organization_reference_is_not_a_foreign_key() -> None:
    # organization lives in the identity service; registry must not couple to its tables.
    assert len(list(models.Team.__table__.c.organization_id.foreign_keys)) == 0
    assert models.Team.__table__.c.organization_id.index is True
