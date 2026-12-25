# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The sessions of a campaign, with their versions."""

import sqlalchemy as sa
from alembic import op

revision = "0009"
down_revision = "0008"


def _is_an_identifier(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(f"length({column}) = 16", name=column)


def _is_a_date(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(f"{column} IS strftime('%Y-%m-%d', {column})", name=column)


def upgrade() -> None:
    """Make the two tables, empty."""
    op.create_table(
        "session",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("date", sa.Text, nullable=False),
        sa.Column("title", sa.Text, nullable=True),
        sa.Column("place", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("campaign_id", "id"),
        sa.UniqueConstraint("campaign_id", "date", "place"),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaign.id"]),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_a_date("date"),
        sqlite_strict=True,
    )
    op.create_table(
        "session_version",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("date", sa.Text, nullable=False),
        sa.Column("title", sa.Text, nullable=True),
        sa.Column("place", sa.Integer, nullable=False),
        sa.Column("change_number", sa.Integer, nullable=False),
        sa.Column("removed", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id", "change_number"),
        sa.ForeignKeyConstraint(
            ["change_number", "campaign_id"], ["change.number", "change.campaign_id"]
        ),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_a_date("date"),
        sa.CheckConstraint("removed IN (0, 1)", name="removed"),
        sqlite_strict=True,
    )
    op.create_index(None, "session_version", ["change_number"])
