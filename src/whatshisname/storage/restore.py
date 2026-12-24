# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Puts a backup in the place of the database, while no server runs.

The order of the steps, and what a process killed at any of them leaves, is in
``docs/design/storage.md``, Putting a backup back; why SQLite's own files must
be gone before the database is replaced, in
``docs/design/reference/sqlite-backup-and-blobs.md``, What a restore is.
"""

import secrets
import shutil
import sqlite3
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Final

from sqlalchemy import delete, inspect, update
from sqlalchemy.exc import SQLAlchemyError

from whatshisname.storage.backups import (
    BACKUPS_NAME,
    UNFINISHED_NAME,
    DamagedCopyError,
    add_backup,
    backup_name,
    hold_backups,
)
from whatshisname.storage.data_folder import DATABASE_NAME, check_folder, lock_folder, reason
from whatshisname.storage.engines import (
    UnusableSqliteError,
    open_for_the_disk,
    open_unchanged,
)
from whatshisname.storage.revisions import (
    UnknownRevisionError,
    UnwrittenLogError,
    compare_revisions,
    put_on_disk,
)
from whatshisname.storage.tables import GENERATION, LOGIN_SESSION

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

BEFORE_RESTORE: Final = "before-restore"
"""What marks the backup of a database that another one replaced."""

_DAMAGED: Final = "damaged"
_CANDIDATE: Final = f"{DATABASE_NAME}.restoring"

_BESIDE: Final = ("-journal", "-wal", "-shm")
"""What SQLite adds to a database's name for the files it keeps beside it."""

_DAMAGE: Final = frozenset({sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB})


class RestoreError(Exception):
    """The backup was not put back. The message says why."""


@dataclass(frozen=True)
class Restored:
    """What a restore did.

    Attributes:
        backup: The file that was put back; it is still there.
        replaced: Where the database it replaced is kept; ``None`` when there
            was none.
        is_damaged: Whether that one could not be read whole, so that it is
            kept as its files were instead of as a backup.
    """

    backup: Path
    replaced: Path | None
    is_damaged: bool


def restore_backup(folder: Path, backup: Path) -> Restored:
    """Put a backup in the place of the folder's database, and keep what it replaces.

    A complete new database is prepared beside the old one and then takes its
    name in one step. It has no login session and a new generation. The backup
    itself is only read.

    Args:
        folder: The folder the operator named.
        backup: The backup; a name without a folder is one in ``backups``.

    Returns:
        What was done.

    Raises:
        DataFolderError: The folder cannot be used, or a server runs on it.
        RestoreError: The backup cannot be used, or it could not be put back.
    """
    check_folder(folder)
    lock = lock_folder(folder)
    try:
        source = folder / BACKUPS_NAME / backup if backup.name == str(backup) else backup
        _check_backup(source)
        with _prepare(source, folder / _CANDIDATE) as candidate:
            return _put_in_place(candidate, folder / DATABASE_NAME, source)
    except (
        OSError,
        sqlite3.Error,
        SQLAlchemyError,
        DamagedCopyError,
        UnusableSqliteError,
        UnknownRevisionError,
        UnwrittenLogError,
    ) as e:
        message = f"{backup} was not put back: {reason(e)}"
        raise RestoreError(message) from e
    finally:
        lock.release()


def _check_backup(backup: Path) -> None:
    """Refuse what is no file, no finished backup, or only a part of a database."""
    if not backup.is_file():
        message = (
            f"there is no file {backup}. Give the name of a file in the folder {BACKUPS_NAME}, "
            "or a whole path as this command sees it, which in a container is not the host's"
        )
        raise RestoreError(message)
    if backup.name == UNFINISHED_NAME:
        # Backing up the present database would remove it, too.
        message = f"{backup} is no backup: it was still being made, or was cut off"
        raise RestoreError(message)
    for end in _BESIDE:
        beside = backup.with_name(backup.name + end)
        if beside.exists():
            message = (
                f"{backup} has {beside.name} beside it, so it is not whole by itself: a backup "
                "the notebook made is one file"
            )
            raise RestoreError(message)


@contextmanager
def _prepare(backup: Path, candidate: Path) -> Iterator[Path]:
    """Make the database that is to be put in place, and remove it if it was not."""
    _remove(candidate)
    try:
        # Before anything is in it: others could read it otherwise.
        candidate.touch(mode=0o600, exist_ok=False)
        # Not through SQLite, which may write to a database it only reads.
        shutil.copyfile(backup, candidate)
        _check_whole(candidate)
        compare_revisions(candidate)
        _begin_anew(candidate)
        if any(file.exists() for file in _files_of(candidate)[1:]):
            # It would not follow the rename, and what it holds would be lost.
            message = "SQLite could not write its write-ahead log back; is the disk full?"
            raise UnwrittenLogError(message)
        put_on_disk(candidate)
        yield candidate
    finally:
        _remove(candidate)


def _check_whole(database: Path) -> None:
    """Refuse a file SQLite finds damaged."""
    with closing(open_unchanged(database)) as connection:
        (answer,) = connection.execute("PRAGMA quick_check(1)").fetchone()
    if answer != "ok":
        message = f"it is damaged: {answer}"
        raise DamagedCopyError(message)


def _begin_anew(database: Path) -> None:
    """End every login session and write a new generation, both or neither.

    A backup made before the revision that brings one of the tables has none;
    the next start of the server makes it. The marker of a running server is
    taken off: a backup of one has it, and no server has run on this copy.
    """
    engine = open_for_the_disk(database)
    try:
        with engine.begin() as connection:
            tables = inspect(connection).get_table_names()
            if LOGIN_SESSION.name in tables:
                connection.execute(delete(LOGIN_SESSION))
            if GENERATION.name in tables:
                anew = {"value": secrets.token_bytes(16), "server_running": 0}
                connection.execute(update(GENERATION).values(**anew))
    finally:
        engine.dispose()


def _put_in_place(candidate: Path, database: Path, source: Path) -> Restored:
    """Keep the present database, then give the candidate its name."""
    # A backup made meanwhile would have the old database open, and its
    # write-ahead log would be taken for the new one's.
    with hold_backups(database) as backups:
        now = datetime.now(UTC)
        replaced = _back_up_present(database, backups, now)
        is_damaged = replaced is None
        if replaced is None:
            replaced = _set_aside(database, now)
        candidate.replace(database)
        put_on_disk(database.parent)
    return Restored(source, replaced, is_damaged=is_damaged and replaced is not None)


def _back_up_present(database: Path, backups: Path, now: datetime) -> Path | None:
    """Back up the database that is to be replaced, unless it is missing or damaged.

    Making the backup also has SQLite write the write-ahead log, which a
    killed server leaves, back into the database.
    """
    if not database.exists() or database.stat().st_size == 0:
        return None
    try:
        backup = add_backup(backups, database, mark=BEFORE_RESTORE, now=now)
    except DamagedCopyError:
        return None
    except (OSError, sqlite3.Error) as e:
        # The low byte is the kind of error, the rest says more of it.
        if getattr(e, "sqlite_errorcode", 0) & 0xFF in _DAMAGE:
            return None
        message = (
            f"nothing was put back, since the present database {database} could not be backed "
            f"up first: {e}"
        )
        raise RestoreError(message) from e
    if any(file.exists() for file in _files_of(database)[1:]):
        message = f"another program has the database {database} open; stop it first"
        raise RestoreError(message)
    return backup


def _set_aside(database: Path, now: datetime) -> Path | None:
    """Rename what is left of a database, so that its files still belong together.

    The database goes first. Without its write-ahead log it would open, and
    lack the last changes; without the database the server does not start.
    """
    kept = _files_of(database.with_name(backup_name(now, _DAMAGED)))
    moved = [
        file.rename(name)
        for file, name in zip(_files_of(database), kept, strict=True)
        if file.exists()
    ]
    put_on_disk(database.parent)
    return moved[0] if moved else None


def _files_of(database: Path) -> tuple[Path, ...]:
    """Name a database's file, then those SQLite may keep beside it."""
    return tuple(database.with_name(database.name + end) for end in ("", *_BESIDE))


def _remove(database: Path) -> None:
    """Remove a database that was being prepared, with what is beside it."""
    for file in _files_of(database):
        file.unlink(missing_ok=True)
