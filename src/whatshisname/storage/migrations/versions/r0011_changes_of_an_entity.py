# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""An index that finds the changes of an entity's entries."""

from alembic import op

revision = "0011"
down_revision = "0010"


def upgrade() -> None:
    """Make the index; the rows stay as they are."""
    op.create_index(None, "entry_version", ["entity_id", "change_number"])
