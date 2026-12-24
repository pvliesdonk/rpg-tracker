# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The one place that opens the database, and so owns every connection setting.

What the server relies on is in ``docs/design/storage.md``; how Python,
SQLAlchemy and SQLite behave here, in
``docs/design/reference/python-sqlite-access.md``.
"""

import sqlite3
from contextlib import closing, contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from sqlalchemy import URL, create_engine, event

from whatshisname.storage.changes import refuse_unrecorded_writes

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from sqlalchemy import Connection, Engine
    from sqlalchemy.pool import ConnectionPoolEntry

OLDEST_SQLITE: Final = (3, 55, 0)
"""The oldest SQLite release the notebook runs on (decision record 0013)."""

BUSY_TIMEOUT_SECONDS: Final = 10.0
"""How long a write waits for the one before it, before it fails.

Far longer than a small write takes, a backup beside it included: at most 0.14
seconds (``docs/decisions/0011-database-access.md``, Durability). A write that
waits this long meets a fault, not a queue.
"""

_BEGIN_TO_WRITE: Final = "BEGIN IMMEDIATE"
"""Begins a database transaction that waits for the write before it at its start."""


class UnusableSqliteError(Exception):
    """The SQLite this Python carries cannot hold the notebook's database safely."""


@dataclass(frozen=True)
class Database:
    """An open database: one engine to write through and one to read through.

    Attributes:
        writer: Its database transactions begin with ``BEGIN IMMEDIATE``, so
            each waits for the write before it at its start and never fails
            half-way on another's commit. What it writes to a table of the
            history goes through ``whatshisname.storage.changes.record_change``.
        reader: Its database transactions wait for no write, and each sees one
            state of the database from its first read on; SQLite refuses a
            write in them.
    """

    writer: Engine
    reader: Engine

    def close(self) -> None:
        """Close every connection that is not in use."""
        self.reader.dispose()
        self.writer.dispose()


def check_sqlite_version() -> None:
    """Refuse a SQLite older than the notebook is designed and tested on.

    Raises:
        UnusableSqliteError: This Python carries an older SQLite.
    """
    if sqlite3.sqlite_version_info < OLDEST_SQLITE:
        oldest = ".".join(str(part) for part in OLDEST_SQLITE)
        message = (
            f"this Python carries SQLite {sqlite3.sqlite_version}; "
            f"the notebook needs {oldest} or later"
        )
        raise UnusableSqliteError(message)


def open_database(path: Path) -> Database:
    """Open the notebook's database, and refuse when it could not be trusted.

    SQLite makes the file when there is none; its folder must exist.

    Args:
        path: The database file.

    Returns:
        The open database; the caller closes it.

    Raises:
        UnusableSqliteError: This Python carries a SQLite that is too old,
            foreign keys stay off on a connection, or the file system does
            not support a write-ahead log.
        sqlite3.OperationalError: SQLite cannot open or make the file, as when
            its folder is missing.
    """
    check_sqlite_version()
    database = Database(
        writer=_make_engine(path, begin=_BEGIN_TO_WRITE, read_only=False),
        reader=_make_engine(path, begin="BEGIN", read_only=True),
    )
    refuse_unrecorded_writes(database.writer)
    try:
        # Connecting applies the settings, so a refusal comes now, not at the
        # first request.
        for engine in (database.writer, database.reader):
            engine.raw_connection().close()
    except BaseException:
        database.close()
        raise
    return database


def open_for_revisions(path: Path) -> Engine:
    """Open the database to change its tables, with foreign keys off.

    Rebuilding a table drops it, which foreign keys would refuse or, worse,
    follow; they can be turned off only here, before a database transaction.
    Nothing but ``whatshisname.storage.revisions``, which checks them itself,
    may use this.

    Args:
        path: The database file.

    Returns:
        An engine that is otherwise the writer; the caller disposes of it.

    Raises:
        UnusableSqliteError: This Python carries a SQLite that is too old.
    """
    check_sqlite_version()
    return _make_engine(path, begin=_BEGIN_TO_WRITE, read_only=False, foreign_keys=False)


def open_for_the_disk(path: Path) -> Engine:
    """Open the database for a write that is on the disk once it is committed.

    A power loss undoes neither it nor any commit before it, of whichever
    connection. Only ``whatshisname.storage.generation`` needs that, and
    ``whatshisname.storage.restore`` for a database no server has yet: every
    other write goes through the writer, which does not wait for the disk.

    Args:
        path: The database file.

    Returns:
        An engine that is otherwise the writer, without its check on writes;
        the caller disposes of it.

    Raises:
        UnusableSqliteError: This Python carries a SQLite that is too old.
    """
    check_sqlite_version()
    return _make_engine(path, begin=_BEGIN_TO_WRITE, read_only=False, synchronous="FULL")


def open_unchanged(path: Path) -> sqlite3.Connection:
    """Open the database to copy it or look at it, changing no setting of it.

    Only for a backup, and for what is asked before the server uses the
    database. The connection may write, although neither does: one that may
    only read leaves SQLite's ``-wal`` and ``-shm`` files behind when the
    server is stopped.

    Args:
        path: The database file, which is not made when it is missing.

    Returns:
        The driver's own connection; the caller closes it.

    Raises:
        UnusableSqliteError: This Python carries a SQLite that is too old.
        sqlite3.OperationalError: SQLite cannot open the file.
    """
    check_sqlite_version()
    return sqlite3.connect(
        f"{path.absolute().as_uri()}?mode=rw", uri=True, timeout=BUSY_TIMEOUT_SECONDS
    )


@contextmanager
def write_without_waiting(database: Database) -> Iterator[Connection]:
    """Write through the writer, or fail at once when another write is going on.

    For a write that a read brings with it and that may be left out: the read
    does not wait for it.

    Args:
        database: The open database.

    Yields:
        A connection in a database transaction, committed when the block ends.

    Raises:
        sqlalchemy.exc.OperationalError: Another write is going on, or the
            database cannot be written.
        sqlite3.Error: The connection was broken already.
    """
    with database.writer.connect() as connection:
        # Through SQLAlchemy the pragma would begin a database transaction
        # first, and wait there.
        driver = connection.connection.cursor()
        driver.execute("PRAGMA busy_timeout = 0")
        try:
            with connection.begin():
                yield connection
        finally:
            # The connection goes back to the pool, for writes that do wait.
            try:
                driver.execute(f"PRAGMA busy_timeout = {int(BUSY_TIMEOUT_SECONDS * 1000)}")
            except sqlite3.Error:
                # A broken connection: the pool makes a new one in its place.
                connection.invalidate()


def _make_engine(
    path: Path,
    *,
    begin: str,
    read_only: bool,
    foreign_keys: bool = True,
    synchronous: str = "NORMAL",
) -> Engine:
    """Make an engine whose connections all carry the notebook's settings.

    Args:
        path: The database file.
        begin: The statement that begins each database transaction.
        read_only: Whether SQLite refuses writes on its connections.
        foreign_keys: Whether SQLite enforces foreign keys on them.
        synchronous: When SQLite waits for the disk on them.

    Returns:
        The engine, not yet connected.
    """
    engine = create_engine(
        URL.create("sqlite", database=str(path)),
        connect_args={
            "timeout": BUSY_TIMEOUT_SECONDS,
            # The way sqlite3 controls database transactions that lets us send
            # BEGIN ourselves. Python will change the default, and SQLAlchemy
            # expects 3.16 to remove it.
            "autocommit": sqlite3.LEGACY_TRANSACTION_CONTROL,
        },
        # What a failing statement was given stays out of its error, and so out
        # of the log: a subject says who the user is, for one.
        hide_parameters=True,
    )

    @event.listens_for(engine, "connect")
    def configure(connection: sqlite3.Connection, _record: ConnectionPoolEntry) -> None:
        # SQLAlchemy closes the connection when this raises.
        _configure(
            connection, read_only=read_only, foreign_keys=foreign_keys, synchronous=synchronous
        )

    @event.listens_for(engine, "begin")
    def send_begin(connection: Connection) -> None:
        connection.exec_driver_sql(begin)

    return engine


def _configure(
    connection: sqlite3.Connection, *, read_only: bool, foreign_keys: bool, synchronous: str
) -> None:
    """Apply the settings to a new connection, outside any database transaction.

    Args:
        connection: The driver's connection, just made.
        read_only: Whether SQLite refuses writes on it.
        foreign_keys: Whether SQLite enforces foreign keys on it.
        synchronous: When SQLite waits for the disk on it.

    Raises:
        UnusableSqliteError: Foreign keys are not what they were set to, or
            the file system does not support a write-ahead log.
    """
    # sqlite3 then sends no BEGIN of its own.
    connection.isolation_level = None
    with closing(connection.cursor()) as cursor:
        # Inside a database transaction this does nothing and says nothing, and
        # a SQLite built without foreign keys answers with no row: so read it back.
        cursor.execute(f"PRAGMA foreign_keys = {int(foreign_keys)}")
        if cursor.execute("PRAGMA foreign_keys").fetchone() != (int(foreign_keys),):
            message = f"SQLite does not turn foreign keys {'on' if foreign_keys else 'off'}"
            raise UnusableSqliteError(message)
        # SQLite does not fail when it cannot: it answers with the mode it kept.
        (mode,) = cursor.execute("PRAGMA journal_mode = WAL").fetchone()
        if mode != "wal":
            message = (
                f"SQLite cannot keep a write-ahead log there (its journal mode stays {mode}). "
                "The database must be on a disk of this machine, not on a network share"
            )
            raise UnusableSqliteError(message)
        cursor.execute(f"PRAGMA synchronous = {synchronous}")
        if read_only:
            # Last, since it would refuse the change to WAL on a new file.
            cursor.execute("PRAGMA query_only = ON")
