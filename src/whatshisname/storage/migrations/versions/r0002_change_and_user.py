# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The changes, and the users who make them with their versions."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    """Make the three tables."""
    op.create_table(
        "user",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("issuer", sa.Text, nullable=False),
        sa.Column("subject", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("issuer", "subject"),
        sa.CheckConstraint("length(id) = 16", name="id"),
        sqlite_strict=True,
    )
    op.create_table(
        "change",
        sa.Column("number", sa.Integer, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary),
        sa.Column("user_id", sa.LargeBinary),
        sa.Column("moment", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("number"),
        sa.UniqueConstraint("number", "campaign_id"),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.CheckConstraint("length(campaign_id) = 16", name="campaign_id"),
        sa.CheckConstraint("length(user_id) = 16", name="user_id"),
        sa.CheckConstraint("moment IS strftime('%Y-%m-%dT%H:%M:%fZ', moment)", name="moment"),
        sqlite_strict=True,
    )
    op.create_table(
        "user_version",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("issuer", sa.Text, nullable=False),
        sa.Column("subject", sa.Text, nullable=False),
        sa.Column("change_number", sa.Integer, nullable=False),
        sa.Column("removed", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id", "change_number"),
        sa.ForeignKeyConstraint(["change_number"], ["change.number"]),
        sa.CheckConstraint("length(id) = 16", name="id"),
        sa.CheckConstraint("removed IN (0, 1)", name="removed"),
        sqlite_strict=True,
    )
    op.create_index(None, "user_version", ["change_number"])
