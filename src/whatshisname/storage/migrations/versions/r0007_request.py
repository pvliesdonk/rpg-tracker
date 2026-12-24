# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What a change keeps of the request that made it, to recognise it a second time."""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"


def upgrade() -> None:
    """Add the two columns, empty for every change there is."""
    for column, length in (("request_id", 16), ("request_fingerprint", 32)):
        check = sa.CheckConstraint(f"length({column}) = {length}", name=column)
        op.add_column("change", sa.Column(column, sa.LargeBinary, check, nullable=True))
    op.create_index(
        None,
        "change",
        ["user_id", "request_id"],
        unique=True,
        sqlite_where=sa.text("request_id IS NOT NULL"),
    )
