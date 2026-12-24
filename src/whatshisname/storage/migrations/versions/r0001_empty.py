# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The database before its first table: only Alembic's note of its revision.

Every table comes with a later revision, that of the part that writes it.
"""

revision = "0001"
down_revision = None


def upgrade() -> None:
    """Make no table."""
