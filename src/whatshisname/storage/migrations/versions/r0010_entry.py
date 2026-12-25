# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The entries of a campaign's journals, with their versions."""

import sqlalchemy as sa
from alembic import op

revision = "0010"
down_revision = "0009"


def _is_an_identifier(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(f"length({column}) = 16", name=column)


def upgrade() -> None:
    """Make the two tables, empty."""
    op.create_table(
        "entry",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("entity_id", sa.LargeBinary, nullable=True),
        sa.Column("session_id", sa.LargeBinary, nullable=False),
        sa.Column("text", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("campaign_id", "id"),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaign.id"]),
        sa.ForeignKeyConstraint(["campaign_id", "entity_id"], ["entity.campaign_id", "entity.id"]),
        sa.ForeignKeyConstraint(
            ["campaign_id", "session_id"], ["session.campaign_id", "session.id"]
        ),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_an_identifier("entity_id"),
        _is_an_identifier("session_id"),
        sqlite_strict=True,
    )
    op.create_index(
        None,
        "entry",
        ["entity_id", "session_id"],
        unique=True,
        sqlite_where=sa.text("entity_id IS NOT NULL"),
    )
    op.create_index(
        None,
        "entry",
        ["campaign_id", "session_id"],
        unique=True,
        sqlite_where=sa.text("entity_id IS NULL"),
    )
    op.create_table(
        "entry_version",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("entity_id", sa.LargeBinary, nullable=True),
        sa.Column("session_id", sa.LargeBinary, nullable=False),
        sa.Column("text", sa.Text, nullable=False),
        sa.Column("change_number", sa.Integer, nullable=False),
        sa.Column("removed", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id", "change_number"),
        sa.ForeignKeyConstraint(
            ["change_number", "campaign_id"], ["change.number", "change.campaign_id"]
        ),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_an_identifier("entity_id"),
        _is_an_identifier("session_id"),
        sa.CheckConstraint("removed IN (0, 1)", name="removed"),
        sqlite_strict=True,
    )
    op.create_index(None, "entry_version", ["change_number"])
