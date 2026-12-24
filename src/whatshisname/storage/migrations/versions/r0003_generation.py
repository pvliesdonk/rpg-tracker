# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The generation, with the marker that says a server is running."""

import secrets

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    """Make the table and its one row: a first generation, and no server running."""
    generation = op.create_table(
        "generation",
        sa.Column("id", sa.Integer, nullable=False),
        sa.Column("value", sa.LargeBinary, nullable=False),
        sa.Column("server_running", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("id = 1", name="id"),
        sa.CheckConstraint("length(value) = 16", name="value"),
        sa.CheckConstraint("server_running IN (0, 1)", name="server_running"),
        sqlite_strict=True,
    )
    op.bulk_insert(generation, [{"id": 1, "value": secrets.token_bytes(16), "server_running": 0}])
