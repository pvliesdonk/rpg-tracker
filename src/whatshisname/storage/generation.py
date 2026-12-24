# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Renews the database's generation when the server's last stop was not clean.

A power loss may undo the last commits, and their numbers are then given to
other changes. What the generation is for, and when the marker is set and
cleared, is in ``docs/design/storage.md``, The generation; why the marker cannot
be cleared on the disk before the commits it speaks for are there, in
``docs/design/reference/sqlite-commit-durability.md``.
"""

import logging
import secrets
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Final, override

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError, StatementError

from whatshisname.storage.engines import Database, UnusableSqliteError, open_for_the_disk
from whatshisname.storage.tables import GENERATION

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from sqlalchemy import Connection

    from whatshisname.storage.folder_lock import FolderLock

_LOG: Final = logging.getLogger(__name__)


class _RunningMarker:
    """The marker in the database that says a server is running on it."""

    def __init__(self, path: Path) -> None:
        """Set nothing yet.

        Args:
            path: The database file.
        """
        self._path = path
        self._is_set = False

    def set(self) -> None:
        """Set the marker, with a new generation when it was still there; both or neither.

        Raises:
            sqlalchemy.exc.SQLAlchemyError: The database cannot be written, or
                has lost its generation.
        """
        with _write_to_the_disk(self._path) as connection:
            was_set = connection.scalars(select(GENERATION.c.server_running)).one()
            now: dict[str, Any] = {"server_running": 1}
            if was_set:
                now["value"] = secrets.token_bytes(16)
            # Of the one row: the table takes no other.
            connection.execute(update(GENERATION).values(**now))
        self._is_set = True
        if was_set:
            _LOG.warning(
                "the server did not stop cleanly last time. If the power failed or the machine "
                "crashed, what was saved in the last moments before it may be gone"
            )

    def clear(self) -> None:
        """Clear the marker this server set, at most once.

        A second time could clear the marker of a server started since. When it
        cannot be cleared the stop goes on: the next start then writes a new
        generation without need, which harms nothing.
        """
        if not self._is_set:
            return
        self._is_set = False
        try:
            with _write_to_the_disk(self._path) as connection:
                connection.execute(update(GENERATION).values(server_running=0))
        except (SQLAlchemyError, sqlite3.Error, UnusableSqliteError) as e:
            reason = e.orig if isinstance(e, StatementError) else e
            _LOG.warning(
                "the database could not record that the server stopped cleanly, so the next "
                "start will say that it did not: %s",
                reason,
            )


@dataclass(frozen=True)
class ServedDatabase(Database):
    """The open database of a running server; closing it is a clean stop.

    Attributes:
        marker: The marker in it that says a server is running.
        lock: The lock on its folder.
    """

    marker: _RunningMarker
    lock: FolderLock

    @override
    def close(self) -> None:
        """Clear the marker, close every connection that is not in use, let go of the folder.

        Call it when the last write is done: the marker speaks for every
        commit before it, and for none after.
        """
        try:
            self.marker.clear()
        finally:
            try:
                super().close()
            finally:
                # Last: the next server may start from here on.
                self.lock.release()


def note_start(database: Database, path: Path, lock: FolderLock) -> ServedDatabase:
    """Note on the disk that a server runs on the database, before it serves anything.

    When the last one did not stop cleanly, the database gets a new generation
    first.

    Args:
        database: The open database.
        path: Its file.
        lock: The lock on its folder.

    Returns:
        The same database, whose ``close`` notes a clean stop as well and
        then releases the lock.

    Raises:
        sqlalchemy.exc.SQLAlchemyError: It could not be noted; the database
            is closed and the lock released then.
    """
    marker = _RunningMarker(path)
    served = ServedDatabase(
        writer=database.writer, reader=database.reader, marker=marker, lock=lock
    )
    try:
        marker.set()
    except BaseException:
        served.close()
        raise
    return served


@contextmanager
def _write_to_the_disk(path: Path) -> Iterator[Connection]:
    """Write in one database transaction that is on the disk when the block ends."""
    engine = open_for_the_disk(path)
    try:
        with engine.begin() as connection:
            yield connection
    finally:
        engine.dispose()
