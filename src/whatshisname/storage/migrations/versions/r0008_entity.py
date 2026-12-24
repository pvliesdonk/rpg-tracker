# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The entities of a campaign, with their versions."""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"


def _is_an_identifier(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(f"length({column}) = 16", name=column)


def _is_yes_or_no(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(f"{column} IN (0, 1)", name=column)


def upgrade() -> None:
    """Make the two tables, empty."""
    op.create_table(
        "entity",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("list_id", sa.LargeBinary, nullable=False),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("summary", sa.Text, nullable=False),
        sa.Column("parent_id", sa.LargeBinary, nullable=True),
        sa.Column("deleted", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("campaign_id", "id"),
        sa.UniqueConstraint("campaign_id", "list_id", "id"),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaign.id"]),
        sa.ForeignKeyConstraint(["campaign_id", "list_id"], ["list.campaign_id", "list.id"]),
        sa.ForeignKeyConstraint(
            ["campaign_id", "list_id", "parent_id"],
            ["entity.campaign_id", "entity.list_id", "entity.id"],
            deferrable=True,
            initially="DEFERRED",
        ),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_an_identifier("list_id"),
        _is_an_identifier("parent_id"),
        _is_yes_or_no("deleted"),
        sqlite_strict=True,
    )
    op.create_table(
        "entity_version",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("list_id", sa.LargeBinary, nullable=False),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("summary", sa.Text, nullable=False),
        sa.Column("parent_id", sa.LargeBinary, nullable=True),
        sa.Column("deleted", sa.Integer, nullable=False),
        sa.Column("change_number", sa.Integer, nullable=False),
        sa.Column("removed", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id", "change_number"),
        sa.ForeignKeyConstraint(
            ["change_number", "campaign_id"], ["change.number", "change.campaign_id"]
        ),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_an_identifier("list_id"),
        _is_an_identifier("parent_id"),
        _is_yes_or_no("deleted"),
        _is_yes_or_no("removed"),
        sqlite_strict=True,
    )
    op.create_index(None, "entity_version", ["change_number"])
