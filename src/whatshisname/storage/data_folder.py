# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Opens the operator's database, brings it up to date first, or backs it up.

It also tells a first start from a loss. The folder is all there is to go by:
what a container sees there with and without a volume is in
``docs/design/reference/container-data-folder.md``, and what each case means in
``docs/design/storage.md``, The data folder.
"""

import logging
import os
import sqlite3
from typing import TYPE_CHECKING, Final

from sqlalchemy.exc import SQLAlchemyError, StatementError

from whatshisname.storage.backups import (
    DamagedCopyError,
    find_unchanged_backup,
    make_backup,
)
from whatshisname.storage.engines import UnusableSqliteError, open_database
from whatshisname.storage.folder_lock import FolderLock
from whatshisname.storage.generation import note_start
from whatshisname.storage.revisions import (
    NOTEBOOK_REVISIONS,
    UnknownRevisionError,
    UnwrittenLogError,
    apply_revisions,
    compare_revisions,
    make_database,
    unfinished_files,
)

if TYPE_CHECKING:
    from pathlib import Path

    from whatshisname.storage.engines import Database

DATABASE_NAME: Final = "notebook.db"
"""The database's file in the data folder."""

BEFORE_UPGRADE: Final = "before-upgrade"
"""What marks a backup made before the database was brought up to date."""

_NAMES_SHOWN: Final = 5

_LOG: Final = logging.getLogger(__name__)


class DataFolderError(Exception):
    """The data folder holds no database the server can use, nor room for a first one.

    The message says what is wrong and what the operator can do about it.
    """


def open_data_folder(folder: Path, revisions: Path = NOTEBOOK_REVISIONS) -> Database:
    """Open the folder's database, making it when the folder is empty.

    A database an older server left is backed up and brought up to date first.
    Until the database is closed it says that a server is running on it
    (``whatshisname.storage.generation``), and the folder is locked: a second
    server is refused before it touches anything.

    The folder itself is never made, and a folder that holds anything but the
    database is refused: a new, empty database there would hide that the
    notebook's own has gone.

    Args:
        folder: The folder the operator named.
        revisions: The folder of revisions; the notebook's own, but in tests.

    Returns:
        The open database; the caller closes it.

    Raises:
        DataFolderError: The folder is missing, cannot be written to or has
            a server on it already, its database has gone or was changed by a
            newer server, or SQLite cannot make, open or keep one there. Or it
            could not be backed up or brought up to date, and is as it was.
    """
    check_folder(folder)
    lock = lock_folder(folder)
    try:
        return _open_locked(folder, revisions, lock)
    except BaseException:
        lock.release()
        raise


def lock_folder(folder: Path) -> FolderLock:
    """Take the folder for this process alone, or refuse.

    Args:
        folder: The folder the operator named.

    Returns:
        The lock; the caller releases it.

    Raises:
        DataFolderError: A server runs on the folder, or it cannot be locked.
    """
    try:
        return FolderLock.take(folder)
    except BlockingIOError as e:
        message = (
            f"a server is already running on the folder {folder}, or a command that needs it "
            "stopped. Never run two on one folder: stop the other one first"
        )
        raise DataFolderError(message) from e
    except OSError as e:
        message = f"the folder {folder} cannot be locked, so a second server would go unseen: {e}"
        raise DataFolderError(message) from e


def _open_locked(folder: Path, revisions: Path, lock: FolderLock) -> Database:
    """Open or make the database of a folder nothing else runs on."""
    path = folder / DATABASE_NAME
    try:
        if path.exists():
            _check_file(path)
            # Before the first connection that sets anything on it.
            _bring_up_to_date(path, revisions)
        else:
            _check_first_start(folder)
            make_database(path, revisions)
        return note_start(open_database(path), path, lock)
    except (
        OSError,
        sqlite3.Error,
        SQLAlchemyError,
        UnusableSqliteError,
        UnknownRevisionError,
        UnwrittenLogError,
    ) as e:
        message = f"the database {path} cannot be used: {reason(e)}"
        raise DataFolderError(message) from e


def _bring_up_to_date(path: Path, revisions: Path) -> None:
    """Apply the revisions the database lacks, if any, with a backup made first."""
    revision, last = compare_revisions(path, revisions)
    if revision == last:
        return
    _LOG.info(
        "the database is at revision %s and this server needs %s. Backing it up first, "
        "once any other backup is done",
        revision,
        last,
    )
    try:
        # A server that is started again and again after a failure would
        # otherwise fill the disk with backups of the same database.
        backup = find_unchanged_backup(path, mark=BEFORE_UPGRADE) or make_backup(
            path, mark=BEFORE_UPGRADE
        )
    except (OSError, sqlite3.Error, DamagedCopyError) as e:
        message = f"the database {path} was not brought up to date, for want of a backup: {e}"
        raise DataFolderError(message) from e
    _LOG.info("the backup is %s. Bringing the database up to date", backup)
    try:
        apply_revisions(path, revisions)
    except Exception as e:
        message = (
            f"the database {path} could not be brought from revision {revision} to {last}, and is "
            f"as it was: {type(e).__name__}: {reason(e)}. The backup made first is {backup}"
        )
        raise DataFolderError(message) from e
    _LOG.info("the database is at revision %s now", last)


def reason(error: Exception) -> object:
    """Say what went wrong without the statement and the link SQLAlchemy adds.

    Args:
        error: What was raised.

    Returns:
        What to show the operator.
    """
    return error.orig if isinstance(error, StatementError) else error


def back_up_data_folder(folder: Path) -> Path:
    """Back up the folder's database, whether or not a server has it open.

    Args:
        folder: The folder the operator named.

    Returns:
        The backup, a new file in the folder's own ``backups``.

    Raises:
        DataFolderError: The folder or its database is missing or cannot be
            used, or no whole copy could be made.
    """
    check_folder(folder)
    path = folder / DATABASE_NAME
    if not path.exists():
        message = (
            f"the folder {folder} has no database {DATABASE_NAME}, so there is nothing to back "
            "up. The server makes one when it first starts; if there was one, it has gone"
        )
        raise DataFolderError(message)
    _check_file(path)
    try:
        return make_backup(path)
    except (OSError, sqlite3.Error, UnusableSqliteError, DamagedCopyError) as e:
        message = f"no backup of the database {path} was made: {e}"
        raise DataFolderError(message) from e


def check_folder(folder: Path) -> None:
    """Refuse a folder that is not there or that the server may not write to.

    Args:
        folder: The folder the operator named.

    Raises:
        DataFolderError: It is one of the two.
    """
    if not folder.is_dir():
        message = (
            f"there is no folder {folder}. Make it, or mount it there in a container; "
            "the server does not make it itself, so that a forgotten volume shows"
        )
        raise DataFolderError(message)
    if not os.access(folder, os.R_OK | os.W_OK | os.X_OK):
        message = (
            f"the server may not read and write in the folder {folder}. "
            f"Let the user it runs as (id {os.geteuid()}) do both"
        )
        raise DataFolderError(message)


def _check_file(path: Path) -> None:
    """Refuse a database that is empty or that the server may not write to."""
    if path.stat().st_size == 0:
        # SQLite would take it for a new database.
        message = (
            f"the database {path} is an empty file, so what it held has gone. "
            "Put a backup back with `whatshisname restore`; "
            "for a new notebook, name an empty folder"
        )
        raise DataFolderError(message)
    if not os.access(path, os.R_OK | os.W_OK):
        message = (
            f"the server may not read and write the database {path}. "
            f"Let the user it runs as (id {os.geteuid()}) do both"
        )
        raise DataFolderError(message)


def _check_first_start(folder: Path) -> None:
    """Refuse to make a first database beside anything but what an earlier try left."""
    unfinished = {path.name for path in unfinished_files(folder / DATABASE_NAME)}
    others = sorted({path.name for path in folder.iterdir()} - unfinished)
    if others:
        shown = ", ".join(others[:_NAMES_SHOWN]) + (", ..." if len(others) > _NAMES_SHOWN else "")
        message = (
            f"the folder {folder} is not empty and has no database {DATABASE_NAME}; it holds "
            f"{shown}. If there was one, put a backup back with `whatshisname restore`. "
            "For a new notebook, name an empty folder"
        )
        raise DataFolderError(message)
