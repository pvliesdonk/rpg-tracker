# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What every read of the notebook's data shares: the database, and the envelope.

A route that reads takes ``DatabaseDep``, is a ``def`` route, so that FastAPI
runs it in a thread, and reads inside one ``read_notebook`` block
(``docs/design/api.md``, A route that reads).
"""

import base64
import struct
from typing import TYPE_CHECKING, Annotated

from fastapi import Depends, Request

from whatshisname.api.schemas import Answer
from whatshisname.storage.engines import Database

if TYPE_CHECKING:
    from whatshisname.storage.reading import Position


async def _open_database(request: Request) -> Database:
    """The database the application was made with.

    Raises:
        RuntimeError: It was made without one, only to be described or to
            test something else.
    """
    database: Database | None = request.app.state.database
    if database is None:
        message = "this application was made without a database, and the route reads it"
        raise RuntimeError(message)
    return database


DatabaseDep = Annotated[Database, Depends(_open_database)]
"""How a route gets the database: the engines, never an open connection."""


def answer[Data](position: Position, data: Data) -> Answer[Data]:
    """Put what a route read in the envelope every read has.

    Args:
        position: The position of the reading the data came from.
        data: One resource, or the whole collection.

    Returns:
        The answer.
    """
    return Answer(position=position_text(position), data=data)


def position_text(position: Position) -> str:
    """Write a position as the text a client keeps and hands back.

    Args:
        position: The position.

    Returns:
        32 letters, digits, ``-`` and ``_``, which need no quoting in an
        address or as an event's id.
    """
    return base64.urlsafe_b64encode(
        struct.pack(">16sQ", position.generation, position.number)
    ).decode("ascii")
