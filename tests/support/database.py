# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What tests do with the notebook's database, past what they test."""

import sqlite3
from contextlib import closing, contextmanager
from typing import TYPE_CHECKING, Any
from uuid import uuid7

from sqlalchemy import event, select

from whatshisname.storage.changes import SentRequest

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from sqlalchemy import Table

    from whatshisname.storage.engines import Database


def rows(database: Database, table: Table) -> list[dict[str, Any]]:
    """Every row of a table, in the order of its primary key."""
    with database.reader.connect() as connection:
        found = connection.execute(select(table).order_by(*table.primary_key))
        return [dict(row) for row in found.mappings()]


def a_request() -> SentRequest:
    """A request nobody has sent yet."""
    return SentRequest(uuid7(), b"a" * 32)


@contextmanager
def statements(database: Database) -> Iterator[list[str]]:
    """Every statement the reader sends within the block."""
    sent: list[str] = []

    def note(_connection: object, _cursor: object, statement: str, *_rest: object) -> None:
        sent.append(statement)

    event.listen(database.reader, "before_cursor_execute", note)
    try:
        yield sent
    finally:
        event.remove(database.reader, "before_cursor_execute", note)


@contextmanager
def another_writing(database: Database, path: Path) -> Iterator[None]:
    """Hold the database, whose file is at ``path``, as a write of someone else's does."""
    with database.writer.connect() as connection:
        # The pool gives this connection again; it then does not wait ten seconds.
        connection.exec_driver_sql("PRAGMA busy_timeout = 0")
    with closing(sqlite3.connect(path, isolation_level=None)) as another:
        another.execute("BEGIN IMMEDIATE")
        yield


def read_generation(path: Path) -> bytes:
    """The generation of a database, whether or not a server has it open."""
    with closing(sqlite3.connect(path)) as connection:
        ((value,),) = connection.execute("SELECT value FROM generation").fetchall()
    assert isinstance(value, bytes)
    return value
