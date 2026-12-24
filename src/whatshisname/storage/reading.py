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

    def knows(self, earlier: Position) -> bool:
        """Tell whether another position is of the history up to this one.

        Args:
            earlier: The position a client hands back.

        Returns:
            False when it is of another generation, or its number was never
            handed out in this one: nobody can tell what has changed since.
        """
        return earlier.generation == self.generation and 0 <= earlier.number <= self.number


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
        yield Reading(connection=connection, position=read_position(connection))


def read_position(connection: Connection) -> Position:
    """Read which change is the latest, in the caller's database transaction.

    Args:
        connection: What to read with, a write's too: its own change is not
            recorded before it ends.

    Returns:
        The position.

    Raises:
        sqlalchemy.exc.SQLAlchemyError: The database cannot be read, or has
            lost its generation.
    """
    return Position(
        generation=connection.scalars(select(GENERATION.c.value)).one(),
        number=connection.scalar(select(func.max(CHANGE.c.number))) or 0,
    )
