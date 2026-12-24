# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Makes the database and brings it up to date, by applying its revisions.

What a revision must be is in ``docs/design/storage.md``; how Alembic behaves
on SQLite, in ``docs/design/reference/sqlite-schema-migrations.md``.
"""

import os
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING, Final

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory

from whatshisname.storage.engines import open_for_revisions, open_unchanged

if TYPE_CHECKING:
    from alembic.runtime.migration import MigrationContext

_ENVIRONMENT: Final = Path(__file__).parent / "migrations"

NOTEBOOK_REVISIONS: Final = _ENVIRONMENT / "versions"
"""The folder of the notebook's own revisions."""


class OrphanedRowsError(Exception):
    """A revision left rows that point at a row that is not there."""


class UnwrittenLogError(Exception):
    """SQLite did not write its write-ahead log back into a new database."""


class UnknownRevisionError(Exception):
    """The database is at a revision this server does not have, or at none."""


def compare_revisions(path: Path, revisions: Path = NOTEBOOK_REVISIONS) -> tuple[str, str]:
    """Read which revision a database is at, changing nothing, and which is the last.

    A revision is never removed, so one that is not here came with a newer
    server.

    Args:
        path: The database file.
        revisions: The folder of revisions; the notebook's own, but in tests.

    Returns:
        The database's revision, and the last one in the folder.

    Raises:
        UnknownRevisionError: The database is at a revision that is not in the
            folder, or the notebook did not make it.
        sqlite3.Error: SQLite cannot read the database.
    """
    with closing(open_unchanged(path)) as connection:
        tables = connection.execute("SELECT name FROM sqlite_schema").fetchall()
        noted = ("alembic_version",) in tables and connection.execute(
            "SELECT version_num FROM alembic_version"
        ).fetchone()
    if not noted:
        message = "it does not say which revision it is at, so the notebook did not make it"
        raise UnknownRevisionError(message)
    (revision,) = noted
    scripts = ScriptDirectory.from_config(_alembic_config(revisions))
    # From the last to the first.
    known = [script.revision for script in scripts.walk_revisions()]
    if revision not in known:
        message = (
            f"a newer version of the server has changed it (to revision {revision}, which this "
            "one does not know). Run that newer version, or put back a backup from before it "
            "with `whatshisname restore`"
        )
        raise UnknownRevisionError(message)
    return revision, known[0]


def unfinished_files(path: Path) -> tuple[Path, ...]:
    """Name the files of a database that is still being made.

    Args:
        path: The database file it is to become.

    Returns:
        The database under its other name, then what SQLite keeps beside it.
    """
    return tuple(path.with_name(f"{path.name}.unfinished{end}") for end in ("", "-wal", "-shm"))


def make_database(path: Path, revisions: Path = NOTEBOOK_REVISIONS) -> None:
    """Make a new database by applying every revision, or make nothing.

    It is made under another name and renamed when it is whole, so a server
    killed on the way leaves no file at ``path``. What it does leave is
    removed first: it held nothing anyone wrote.

    Args:
        path: The file to make; its folder must exist.
        revisions: The folder of revisions; the notebook's own, but in tests.

    Raises:
        FileExistsError: There is a file already; it is left alone.
        UnwrittenLogError: SQLite kept its write-ahead log, as on a full disk.
    """
    if path.exists():
        raise FileExistsError(path)
    # SQLite would replay an old write-ahead log over the new file.
    _remove_unfinished(path)
    try:
        apply_revisions(unfinished_files(path)[0], revisions)
        _put_in_place(path)
    except BaseException:
        _remove_unfinished(path)
        raise
    # Otherwise a power loss could undo the rename after someone has written to
    # the database, and the next start would remove that as unfinished.
    put_on_disk(path.parent)


def _put_in_place(path: Path) -> None:
    """Give the database that was made for ``path`` its name."""
    unfinished, log, _ = unfinished_files(path)
    if log.exists():
        # It would not follow the rename, and what it holds would be lost.
        message = "SQLite could not write its write-ahead log back; is the disk full?"
        raise UnwrittenLogError(message)
    unfinished.rename(path)


def _remove_unfinished(path: Path) -> None:
    """Remove what making a database at ``path`` left behind."""
    for file in unfinished_files(path):
        file.unlink(missing_ok=True)


def put_on_disk(path: Path) -> None:
    """Have the operating system write a file or folder to the disk now.

    Args:
        path: A file, for what is in it, or a folder, for the names in it: a
            power loss can undo a rename until its folder is written.
    """
    # SonarQube takes the path for one an attacker chose (pythonsecurity:S8707).
    # It is in the folder the operator named, and nothing is read or written.
    descriptor = os.open(path, os.O_RDONLY)  # NOSONAR
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def apply_revisions(
    path: Path, revisions: Path = NOTEBOOK_REVISIONS, *, up_to: str = "head"
) -> None:
    """Apply the revisions a database lacks, all in one database transaction.

    When one fails, none is applied: the database is as it was. This makes no
    backup first, and SQLite makes the file when there is none: to make a
    database, call ``make_database``.

    Args:
        path: The database file.
        revisions: The folder of revisions; the notebook's own, but in tests.
        up_to: The last revision to apply; all of them unless given.

    Raises:
        OrphanedRowsError: A revision left rows that point at nothing.
    """
    config = _alembic_config(revisions)
    engine = open_for_revisions(path)
    try:
        with engine.connect() as connection:
            config.attributes["connection"] = connection
            command.upgrade(config, up_to)
    finally:
        engine.dispose()


def _alembic_config(revisions: Path) -> Config:
    """Tell Alembic where its environment and a folder of revisions are."""
    config = Config()
    config.set_main_option("script_location", str(_ENVIRONMENT))
    config.set_main_option("version_locations", str(revisions))
    config.set_main_option("path_separator", "newline")
    return config


def refuse_orphans(ctx: MigrationContext, *_: object, **_step: object) -> None:
    """Fail the revision just applied when a row points at nothing.

    Foreign keys are off while revisions run, so this is what holds them.
    Alembic calls it inside the run's database transaction, which raising
    rolls back, with the revisions before this one.

    Args:
        ctx: Alembic's context, with the connection the revision ran on.
        *_: Nothing: Alembic's type allows it, its code names every argument.
        **_step: What else Alembic says of the revision.

    Raises:
        OrphanedRowsError: ``PRAGMA foreign_key_check`` reports a row.
    """
    connection = ctx.connection
    assert connection is not None  # noqa: S101 -- only Alembic's offline mode has none
    orphans = connection.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
    if orphans:
        tables = ", ".join(sorted({row[0] for row in orphans}))
        message = f"the revision left {len(orphans)} row(s) that point at nothing, in: {tables}"
        raise OrphanedRowsError(message)
