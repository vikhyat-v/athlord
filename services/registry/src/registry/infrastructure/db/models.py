"""SQLAlchemy models for the athlete registry bounded context.

Operational entities (teams, athletes, profiles, matches, clips) live in the ``registry``
schema. Sensitive health data (medical records, injuries) lives in the separate ``medical``
schema with its own access controls. Cross-schema foreign keys tie health rows back to the
athlete they concern while keeping the data physically segregated.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime

from athlord_persistence import TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from registry.infrastructure.db.base import MEDICAL_SCHEMA, Base


class Team(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A team belonging to an organization.

    ``organization_id`` references the identity context and is therefore stored as a plain,
    indexed UUID rather than a foreign key (no cross-service database coupling).

    Attributes:
        organization_id: Owning organization (logical reference to the identity context).
        name: Team name.
        sport: Sport discipline (e.g. ``"football"``).
        athletes: Athletes rostered to this team.
        matches: Matches this team played.
    """

    __tablename__ = "teams"

    organization_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    sport: Mapped[str] = mapped_column(String(64), nullable=False)

    athletes: Mapped[list[Athlete]] = relationship(back_populates="team")
    matches: Mapped[list[Match]] = relationship(back_populates="team")


class Athlete(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """An individual athlete.

    Attributes:
        team_id: Current team.
        external_ref: Optional external identifier (federation/provider id).
        given_name: First name.
        family_name: Family name.
        dob: Date of birth (drives age-based normative comparisons).
        sex: Biological sex, used for physiological reference ranges.
        position: Playing position/role.
        dominant_side: ``"left"`` / ``"right"`` / ``"bilateral"`` (biomechanics asymmetry).
        status: Roster status (``"active"``, ``"injured"``, ``"retired"``).
        team: The current team.
        profiles: Time-dated anthropometric/physiological profiles.
    """

    __tablename__ = "athletes"

    team_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    external_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    given_name: Mapped[str] = mapped_column(String(100), nullable=False)
    family_name: Mapped[str] = mapped_column(String(100), nullable=False)
    dob: Mapped[date | None] = mapped_column(Date, nullable=True)
    sex: Mapped[str] = mapped_column(String(16), nullable=False, default="unspecified")
    position: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    dominant_side: Mapped[str] = mapped_column(String(16), nullable=False, default="right")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")

    team: Mapped[Team] = relationship(back_populates="athletes")
    profiles: Mapped[list[AthleteProfile]] = relationship(
        back_populates="athlete", cascade="all, delete-orphan"
    )


class AthleteProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A time-dated snapshot of an athlete's anthropometry and baselines.

    Kept as history (many rows per athlete) rather than mutating a single row, so analyses stay
    reproducible against the profile that was current at analysis time.

    Attributes:
        athlete_id: The athlete this profile describes.
        effective_from: When this profile became current.
        height_cm: Standing height in centimetres.
        mass_kg: Body mass in kilograms.
        wingspan_cm: Arm span in centimetres (optional).
        baselines: Free-form baselines (VO2max, resting HR, jump norms, ...) as JSON.
        athlete: The described athlete.
    """

    __tablename__ = "athlete_profiles"

    athlete_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    height_cm: Mapped[float] = mapped_column(Float, nullable=False)
    mass_kg: Mapped[float] = mapped_column(Float, nullable=False)
    wingspan_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    baselines: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    athlete: Mapped[Athlete] = relationship(back_populates="profiles")


class Match(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A match or training session that video/sensor data is captured from.

    Attributes:
        team_id: The team this fixture belongs to.
        kickoff: Start time (UTC).
        opponent: Opponent name (empty for training sessions).
        competition: Competition/context label.
        venue: Venue name.
        conditions: Environmental context (weather, surface, altitude) as JSON, consumed by
            the environment agent.
        clips: Video clips extracted from this match.
        team: The owning team.
    """

    __tablename__ = "matches"

    team_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    kickoff: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    opponent: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    competition: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    venue: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    conditions: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    clips: Mapped[list[Clip]] = relationship(back_populates="match")
    team: Mapped[Team] = relationship(back_populates="matches")


class Clip(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A video clip: the primary analysis input.

    Attributes:
        match_id: Parent match (optional; standalone uploads have none).
        athlete_id: Focal athlete (optional; team clips have none).
        video_uri: Canonical URI of the source video.
        storage_key: Object-storage key of the stored/transcoded asset.
        fps: Frame rate.
        duration_s: Duration in seconds.
        width: Frame width in pixels.
        height: Frame height in pixels.
        source_type: Origin (``"broadcast"``, ``"training"``, ``"drone"``, ``"slowmo"``).
        match: The parent match, if any.
    """

    __tablename__ = "clips"

    match_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("matches.id", ondelete="SET NULL"), nullable=True, index=True
    )
    athlete_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("athletes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    video_uri: Mapped[str] = mapped_column(String(1024), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(1024), nullable=False, default="")
    fps: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    duration_s: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    width: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    height: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source_type: Mapped[str] = mapped_column(String(32), nullable=False, default="broadcast")

    match: Mapped[Match | None] = relationship(back_populates="clips")


class MedicalRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A health record for an athlete, stored in the restricted ``medical`` schema.

    ``data`` is application-layer encrypted before persistence; this table holds only the
    ciphertext plus non-sensitive routing metadata.

    Attributes:
        athlete_id: The athlete the record concerns (cross-schema FK to registry).
        category: Record category (``"screening"``, ``"treatment"``, ``"assessment"``).
        severity: Clinical severity label.
        data: Encrypted clinical payload (JSON envelope).
        recorded_at: When the record was taken.
        recorded_by: The clinician user id (logical reference to identity).
    """

    __tablename__ = "medical_records"
    __table_args__ = {"schema": MEDICAL_SCHEMA}

    athlete_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("registry.athletes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), nullable=False, default="info")
    data: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    recorded_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)


class Injury(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A tracked injury episode, in the restricted ``medical`` schema.

    Consumed (in aggregate, access-controlled form) by the sports-medicine agent for injury
    risk and load-management reasoning.

    Attributes:
        athlete_id: The affected athlete (cross-schema FK to registry).
        body_region: Anatomical region (e.g. ``"hamstring"``, ``"acl"``, ``"ankle"``).
        diagnosis: Clinical diagnosis text.
        mechanism: Injury mechanism (``"non-contact"``, ``"contact"``, ``"overuse"``).
        severity: Severity grade.
        status: Lifecycle status (``"active"``, ``"rehab"``, ``"resolved"``).
        onset_date: When the injury occurred.
        resolved_date: When cleared to return (``NULL`` while ongoing).
    """

    __tablename__ = "injuries"
    __table_args__ = {"schema": MEDICAL_SCHEMA}

    athlete_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("registry.athletes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    body_region: Mapped[str] = mapped_column(String(64), nullable=False)
    diagnosis: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    mechanism: Mapped[str] = mapped_column(String(32), nullable=False, default="non-contact")
    severity: Mapped[str] = mapped_column(String(32), nullable=False, default="minor")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")
    onset_date: Mapped[date] = mapped_column(Date, nullable=False)
    resolved_date: Mapped[date | None] = mapped_column(Date, nullable=True)
