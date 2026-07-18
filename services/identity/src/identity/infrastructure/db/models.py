"""SQLAlchemy models for the identity & access bounded context.

Implements a role-based access-control (RBAC) model: organizations contain users; users are
granted roles; roles bundle permissions. Refresh tokens back rotating JWT authentication. All
tables live in the ``identity`` schema (see ``docs/architecture/05-data-architecture.md``).
"""

from __future__ import annotations

import uuid
from datetime import datetime

from athlord_persistence import TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from identity.infrastructure.db.base import Base


class Organization(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A customer organization (club, federation, or institution).

    Attributes:
        name: Unique organization name.
        tier: Commercial tier controlling quotas/features (e.g. ``"pro"``, ``"elite"``).
        users: Users belonging to this organization.
    """

    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    tier: Mapped[str] = mapped_column(String(32), nullable=False, default="standard")

    users: Mapped[list[User]] = relationship(back_populates="organization")


class User(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """An authenticated principal scoped to a single organization.

    Attributes:
        organization_id: Owning organization.
        email: Login identifier, unique across the platform.
        hashed_password: Argon2/bcrypt hash; the plaintext never leaves the edge.
        full_name: Display name.
        is_active: Whether the account may authenticate.
        is_superuser: Platform-wide administrative override.
        organization: The owning organization.
        roles: Roles granted to this user.
        refresh_tokens: Outstanding refresh tokens issued to this user.
    """

    __tablename__ = "users"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    organization: Mapped[Organization] = relationship(back_populates="users")
    roles: Mapped[list[Role]] = relationship(
        secondary="identity.user_roles", back_populates="users"
    )
    refresh_tokens: Mapped[list[RefreshToken]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Role(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A named bundle of permissions (e.g. ``coach``, ``analyst``, ``medical``).

    Attributes:
        name: Unique role name.
        description: Human-readable purpose.
        permissions: Permissions granted by this role.
        users: Users holding this role.
    """

    __tablename__ = "roles"

    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    permissions: Mapped[list[Permission]] = relationship(
        secondary="identity.role_permissions", back_populates="roles"
    )
    users: Mapped[list[User]] = relationship(
        secondary="identity.user_roles", back_populates="roles"
    )


class Permission(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A fine-grained capability, addressed by a stable machine ``code``.

    Attributes:
        code: Unique permission code (e.g. ``"analysis:create"``).
        description: Human-readable purpose.
        roles: Roles that include this permission.
    """

    __tablename__ = "permissions"

    code: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    roles: Mapped[list[Role]] = relationship(
        secondary="identity.role_permissions", back_populates="permissions"
    )


class RolePermission(Base):
    """Association row linking a role to a permission."""

    __tablename__ = "role_permissions"

    role_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True
    )
    permission_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True
    )


class UserRole(Base):
    """Association row granting a role to a user."""

    __tablename__ = "user_roles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    role_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True
    )


class RefreshToken(Base, UUIDPrimaryKeyMixin):
    """A rotating refresh token backing JWT session renewal.

    Only the hash of the token is stored, so a database leak cannot be replayed. Rotation is
    enforced by revoking the previous token whenever a new one is issued.

    Attributes:
        user_id: Owning user.
        token_hash: SHA-256 hash of the opaque refresh token (unique).
        issued_at: When the token was minted.
        expires_at: Absolute expiry.
        revoked_at: When the token was revoked, if it has been.
        user_agent: Client user-agent captured at issue time (audit).
        ip_address: Client IP captured at issue time (audit).
        user: The owning user.
    """

    __tablename__ = "refresh_tokens"
    __table_args__ = (UniqueConstraint("token_hash"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    user_agent: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    ip_address: Mapped[str] = mapped_column(String(45), nullable=False, default="")

    user: Mapped[User] = relationship(back_populates="refresh_tokens")
