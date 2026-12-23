# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Opens or backs up the operator's database, and tells a first start from a loss.

The folder is all there is to go by: what a container sees there with and
without a volume is in ``docs/design/reference/container-data-folder.md``, and
what each case means in ``docs/design/storage.md``, The data folder.
"""

import os
import sqlite3
from typing import TYPE_CHECKING, Final

from sqlalchemy.exc import SQLAlchemyError, StatementError

from whatshisname.storage.backups import DamagedCopyError, make_backup
from whatshisname.storage.engines import UnusableSqliteError, open_database
from whatshisname.storage.revisions import (
    UnknownRevisionError,
    UnwrittenLogError,
    make_database,
    refuse_unknown_revision,
    unfinished_files,
)

if TYPE_CHECKING:
    from pathlib import Path

    from whatshisname.storage.engines import Database

DATABASE_NAME: Final = "notebook.db"
"""The database's file in the data folder."""

_NAMES_SHOWN: Final = 5


class DataFolderError(Exception):
    """The data folder holds no database the server can use, nor room for a first one.

    The message says what is wrong and what the operator can do about it.
    """


def open_data_folder(folder: Path) -> Database:
    """Open the folder's database, making it when the folder is empty.

    The folder itself is never made, and a folder that holds anything but the
    database is refused: a new, empty database there would hide that the
    notebook's own has gone.

    Args:
        folder: The folder the operator named.

    Returns:
        The open database; the caller closes it.

    Raises:
        DataFolderError: The folder is missing or cannot be written to, its
            database has gone or was changed by a newer server, or SQLite
            cannot make, open or keep one there.
    """
    _check_folder(folder)
    path = folder / DATABASE_NAME
    try:
        if path.exists():
            _check_file(path)
            # Before the first connection that sets anything on it.
            refuse_unknown_revision(path)
        else:
            _check_first_start(folder)
            make_database(path)
        return open_database(path)
    except (
        OSError,
        sqlite3.Error,
        SQLAlchemyError,
        UnusableSqliteError,
        UnknownRevisionError,
        UnwrittenLogError,
    ) as e:
        # SQLAlchemy's own text adds the statement and a link to its manual.
        reason = e.orig if isinstance(e, StatementError) else e
        message = f"the database {path} cannot be used: {reason}"
        raise DataFolderError(message) from e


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
    _check_folder(folder)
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


def _check_folder(folder: Path) -> None:
    """Refuse a folder that is not there or that the server may not write to."""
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
            "Put it back from a backup; for a new notebook, name an empty folder"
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
            f"{shown}. If there was one, put it back, from a backup if need be. "
            "For a new notebook, name an empty folder"
        )
        raise DataFolderError(message)
