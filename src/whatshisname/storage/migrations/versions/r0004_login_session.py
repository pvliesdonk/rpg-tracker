# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login sessions."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"


def _is_a_moment(column: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(
        f"{column} IS strftime('%Y-%m-%dT%H:%M:%fZ', {column})",
        name=column,
    )


def upgrade() -> None:
    """Make the table, empty."""
    op.create_table(
        "login_session",
        sa.Column("id_hash", sa.LargeBinary, nullable=False),
        sa.Column("user_id", sa.LargeBinary, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("began", sa.Text, nullable=False),
        sa.Column("last_used", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("id_hash"),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.CheckConstraint("length(id_hash) = 32", name="id_hash"),
        sa.CheckConstraint("length(user_id) = 16", name="user_id"),
        _is_a_moment("began"),
        _is_a_moment("last_used"),
        sqlite_strict=True,
    )
