# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Copies the database while it is in use, into the folder of backups beside it.

What a backup is and what may go wrong is in ``docs/design/storage.md``,
Backups; how SQLite copies a database in use, in
``docs/design/reference/sqlite-backup-and-blobs.md``.
"""

import fcntl
import os
import sqlite3
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Final

from whatshisname.storage.engines import open_unchanged
from whatshisname.storage.revisions import put_on_disk

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

BACKUPS_NAME: Final = "backups"
"""The folder of backups, beside the database."""

UNFINISHED_NAME: Final = "unfinished.db"
"""The backup that is being made, or was cut off; the next one removes it."""

_UNFINISHED_FILES: Final = tuple(UNFINISHED_NAME + end for end in ("", "-journal", "-wal", "-shm"))

_PART: Final = 1 << 20


class DamagedCopyError(Exception):
    """The copy did not pass SQLite's check, so it is no backup."""


def make_backup(
    database: Path, *, mark: str = "", now: Callable[[], datetime] = lambda: datetime.now(UTC)
) -> Path:
    """Copy the database, whole and as it is at one moment, to a new file.

    Others may go on reading and writing. The copy gets its name only once it
    is whole, checked and on the disk; until then it is ``unfinished.db``,
    which a process that is killed leaves behind and the next backup removes.
    Nothing else in the folder is ever removed or replaced. A second backup
    at the same time waits for the first.

    Args:
        database: The database file; the folder of backups is made beside it.
        mark: What to add to the name, after the moment: why it was made.
        now: The clock that dates the backup, in UTC.

    Returns:
        The backup.

    Raises:
        OSError: The folder or a file in it cannot be made or written to, or
            there is a backup of that name already.
        sqlite3.Error: SQLite cannot read the database or write the copy, as
            on a full disk.
        UnusableSqliteError: This Python carries a SQLite that is too old.
        DamagedCopyError: The copy did not pass SQLite's check.
    """
    with hold_backups(database) as folder:
        return add_backup(folder, database, mark=mark, now=now())


@contextmanager
def hold_backups(database: Path) -> Iterator[Path]:
    """Keep every other backup of the database off, once one being made is done.

    Args:
        database: The database file; the folder of backups is made beside it.

    Yields:
        The folder of backups.

    Raises:
        OSError: The folder cannot be made or locked.
    """
    folder = database.parent / BACKUPS_NAME
    folder.mkdir(mode=0o700, exist_ok=True)
    put_on_disk(folder.parent)
    with _alone_in(folder):
        yield folder


def add_backup(folder: Path, database: Path, *, mark: str, now: datetime) -> Path:
    """Make a backup, as ``make_backup`` does, for whoever holds the folder already.

    Args:
        folder: The folder of backups, as ``hold_backups`` gave it.
        database: The database file.
        mark: What to add to the name.
        now: The moment that dates the backup, in UTC.

    Returns:
        The backup. What it raises is what ``make_backup`` does.
    """
    # A killed process holds no lock, so nobody is at work on this file.
    _remove_unfinished(folder)
    backup = folder / backup_name(now, mark)
    if backup.exists():
        # The rename below would replace it.
        raise FileExistsError(backup)
    unfinished = folder / UNFINISHED_NAME
    try:
        # Before SQLite opens it: SQLite would let others read it.
        unfinished.touch(mode=0o600, exist_ok=False)
        _copy(database, unfinished)
        put_on_disk(unfinished)
        unfinished.rename(backup)
    finally:
        _remove_unfinished(folder)
    put_on_disk(folder)
    return backup


def find_unchanged_backup(database: Path, *, mark: str) -> Path | None:
    """Find a backup that still holds exactly what the database does.

    Both files are read whole and compared. In any doubt there is none, so
    that a new one is made. Nothing in this process may have the database
    open: closing a file it reads would drop SQLite's locks on it.

    Args:
        database: The database file.
        mark: Why the backup was made; only the newest with it is looked at.

    Returns:
        The backup, or ``None``.
    """
    if database.with_name(f"{database.name}-wal").exists():
        # Some of what the database holds is in there.
        return None
    try:
        newest = max((database.parent / BACKUPS_NAME).glob(f"notebook-*-{mark}.db"), default=None)
        return newest if newest and _hold_the_same(database, newest) else None
    except OSError:
        return None


def _hold_the_same(database: Path, backup: Path) -> bool:
    """Compare two database files, byte for byte but for SQLite's own counters."""
    # SonarQube takes the paths for ones an attacker chose (pythonsecurity:S8707).
    # They are in the folder the operator named, and nothing read is shown.
    with database.open("rb") as one, backup.open("rb") as other:  # NOSONAR
        if _without_counters(one.read(100)) != _without_counters(other.read(100)):
            return False
        while (part := one.read(_PART)) == other.read(_PART):
            if not part:
                return True
        return False


def _without_counters(header: bytes) -> bytes:
    """Leave out of a database's header what a backup writes anew there.

    That is the journal mode (bytes 18 and 19), the count of changes to the
    file (24 to 27) and to its tables' layout (40 to 43, always 1 in a
    backup), and at which count by which SQLite the file was written (92 to
    99). None says what the database holds; any other difference counts.
    """
    return header[:18] + header[20:24] + header[28:40] + header[44:92]


def backup_name(moment: datetime, mark: str) -> str:
    """Name a backup so that names sort by time, on any file system.

    Args:
        moment: When it is made, in UTC.
        mark: Why, or an empty text.

    Returns:
        The file's name.
    """
    return f"notebook-{moment:%Y-%m-%dT%H-%M-%S.%fZ}{mark and f'-{mark}'}.db"


@contextmanager
def _alone_in(folder: Path) -> Iterator[None]:
    """Hold the folder's lock, once whoever has it is done or has died."""
    descriptor = os.open(folder, os.O_RDONLY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def _remove_unfinished(folder: Path) -> None:
    """Remove the copy that was not finished, and what SQLite keeps beside it."""
    for name in _UNFINISHED_FILES:
        (folder / name).unlink(missing_ok=True)


def _copy(database: Path, copy: Path) -> None:
    """Copy the database in one step, and check the copy."""
    with closing(open_unchanged(database)) as source, closing(sqlite3.connect(copy)) as target:
        source.backup(target, progress=_refuse_to_wait)
        # The copy says of itself that it has a write-ahead log. Without one it
        # can be opened where nothing may be written beside it.
        target.execute("PRAGMA journal_mode = DELETE")
        (answer,) = target.execute("PRAGMA quick_check(1)").fetchone()
    if answer != "ok":
        message = f"the copy did not pass SQLite's check, so the database may be damaged: {answer}"
        raise DamagedCopyError(message)


def _refuse_to_wait(status: int, _remaining: int, _total: int) -> None:
    """End a backup that found the database locked, which Python would retry forever."""
    if status in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
        message = "another program keeps it locked"
        raise sqlite3.OperationalError(message)
