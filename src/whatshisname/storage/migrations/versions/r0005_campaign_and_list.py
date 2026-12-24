# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The campaigns and their lists, each with their versions."""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"


def _is_an_identifier(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(f"length({column}) = 16", name=column)


def _is_yes_or_no(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(f"{column} IN (0, 1)", name=column)


def upgrade() -> None:
    """Make the four tables, empty."""
    op.create_table(
        "campaign",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("archived", sa.Integer, nullable=False),
        sa.Column("first_session_number", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        _is_an_identifier("id"),
        _is_yes_or_no("archived"),
        sqlite_strict=True,
    )
    op.create_table(
        "campaign_version",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("archived", sa.Integer, nullable=False),
        sa.Column("first_session_number", sa.Integer, nullable=False),
        sa.Column("change_number", sa.Integer, nullable=False),
        sa.Column("removed", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id", "change_number"),
        sa.ForeignKeyConstraint(["change_number", "id"], ["change.number", "change.campaign_id"]),
        _is_an_identifier("id"),
        _is_yes_or_no("archived"),
        _is_yes_or_no("removed"),
        sqlite_strict=True,
    )
    op.create_index(None, "campaign_version", ["change_number"])
    op.create_table(
        "list",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("place", sa.Integer, nullable=False),
        sa.Column("has_checkbox", sa.Integer, nullable=False),
        sa.Column("archived", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("campaign_id", "id"),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaign.id"]),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_yes_or_no("has_checkbox"),
        _is_yes_or_no("archived"),
        sqlite_strict=True,
    )
    op.create_table(
        "list_version",
        sa.Column("id", sa.LargeBinary, nullable=False),
        sa.Column("campaign_id", sa.LargeBinary, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("place", sa.Integer, nullable=False),
        sa.Column("has_checkbox", sa.Integer, nullable=False),
        sa.Column("archived", sa.Integer, nullable=False),
        sa.Column("change_number", sa.Integer, nullable=False),
        sa.Column("removed", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id", "change_number"),
        sa.ForeignKeyConstraint(
            ["change_number", "campaign_id"], ["change.number", "change.campaign_id"]
        ),
        _is_an_identifier("id"),
        _is_an_identifier("campaign_id"),
        _is_yes_or_no("has_checkbox"),
        _is_yes_or_no("archived"),
        _is_yes_or_no("removed"),
        sqlite_strict=True,
    )
    op.create_index(None, "list_version", ["change_number"])
