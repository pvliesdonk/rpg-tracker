# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What tests read from the notebook's database, past what they test."""

import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

if TYPE_CHECKING:
    from pathlib import Path

    from sqlalchemy import Table

    from whatshisname.storage.engines import Database


def rows(database: Database, table: Table) -> list[dict[str, Any]]:
    """Every row of a table, in the order of its primary key."""
    with database.reader.connect() as connection:
        found = connection.execute(select(table).order_by(*table.primary_key))
        return [dict(row) for row in found.mappings()]


def read_generation(path: Path) -> bytes:
    """The generation of a database, whether or not a server has it open."""
    with closing(sqlite3.connect(path)) as connection:
        ((value,),) = connection.execute("SELECT value FROM generation").fetchall()
    assert isinstance(value, bytes)
    return value
