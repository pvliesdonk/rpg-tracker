# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Reads the notebook together with the position in the history the answer is true up to.

What a position is for: decision 0018 and ``docs/design/api.md``, Positions.
"""

from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING

from sqlalchemy import func, select

from whatshisname.storage.tables import CHANGE, GENERATION

if TYPE_CHECKING:
    from collections.abc import Iterator

    from sqlalchemy import Connection

    from whatshisname.storage.engines import Database


@dataclass(frozen=True)
class Position:
    """A place in the notebook's history.

    Attributes:
        generation: The database's generation, 16 bytes. The numbers of another
            one may name other changes.
        number: The number of the latest change, in any history; 0 before the
            first one.
    """

    generation: bytes
    number: int


@dataclass(frozen=True)
class Reading:
    """One state of the notebook, to read from.

    Attributes:
        connection: What to read with, inside the block that gave it only.
        position: The latest change that state has.
    """

    connection: Connection
    position: Position


@contextmanager
def read_notebook(database: Database) -> Iterator[Reading]:
    """Read in one database transaction, so that all of it is of one state.

    It waits for no write, and a change committed meanwhile is not seen. Use
    it inside one function that runs in a thread: a connection is one thread's
    at a time.

    Args:
        database: The open database.

    Yields:
        The connection to read with, and the position of what it reads.

    Raises:
        sqlalchemy.exc.SQLAlchemyError: The database cannot be read, or has
            lost its generation.
    """
    with database.reader.begin() as connection:
        position = Position(
            generation=connection.scalars(select(GENERATION.c.value)).one(),
            number=connection.scalar(select(func.max(CHANGE.c.number))) or 0,
        )
        yield Reading(connection=connection, position=position)
