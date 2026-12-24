# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What tests read from the notebook's database, past what they test."""

from typing import TYPE_CHECKING, Any

from sqlalchemy import select

if TYPE_CHECKING:
    from sqlalchemy import Table

    from whatshisname.storage.engines import Database


def rows(database: Database, table: Table) -> list[dict[str, Any]]:
    """Every row of a table, in the order of its primary key."""
    with database.reader.connect() as connection:
        found = connection.execute(select(table).order_by(*table.primary_key))
        return [dict(row) for row in found.mappings()]
