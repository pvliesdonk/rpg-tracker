# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Makes the database by applying its revisions, the one way its tables change.

What a revision must be is in ``docs/design/storage.md``; how Alembic behaves
on SQLite, in ``docs/design/reference/sqlite-schema-migrations.md``.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Final

from alembic import command
from alembic.config import Config

from whatshisname.storage.engines import open_for_revisions

if TYPE_CHECKING:
    from alembic.runtime.migration import MigrationContext

_ENVIRONMENT: Final = Path(__file__).parent / "migrations"

NOTEBOOK_REVISIONS: Final = _ENVIRONMENT / "versions"
"""The folder of the notebook's own revisions."""


class OrphanedRowsError(Exception):
    """A revision left rows that point at a row that is not there."""


def make_database(path: Path, revisions: Path = NOTEBOOK_REVISIONS) -> None:
    """Make a new database by applying every revision, or make nothing.

    Args:
        path: The file to make; its folder must exist.
        revisions: The folder of revisions; the notebook's own, but in tests.

    Raises:
        FileExistsError: There is a file already; it is left alone.
    """
    # SQLite takes an empty file for a new database.
    path.touch(exist_ok=False)
    try:
        apply_revisions(path, revisions)
    except BaseException:
        # The revisions before the one that failed were committed. SQLite's
        # write-ahead log stays when it could not be written back, as on a
        # full disk, and would be replayed over the next file made here.
        for suffix in ("", "-wal", "-shm"):
            path.with_name(path.name + suffix).unlink(missing_ok=True)
        raise


def apply_revisions(
    path: Path, revisions: Path = NOTEBOOK_REVISIONS, *, up_to: str = "head"
) -> None:
    """Apply the revisions a database lacks, each in one database transaction.

    A revision that fails leaves the database as the one before it did, and
    ends the run. This makes no backup first, and SQLite makes the file when
    there is none: to make a database, call ``make_database``.

    Args:
        path: The database file.
        revisions: The folder of revisions; the notebook's own, but in tests.
        up_to: The last revision to apply; all of them unless given.

    Raises:
        OrphanedRowsError: A revision left rows that point at nothing.
    """
    config = Config()
    config.set_main_option("script_location", str(_ENVIRONMENT))
    config.set_main_option("version_locations", str(revisions))
    config.set_main_option("path_separator", "newline")
    engine = open_for_revisions(path)
    try:
        with engine.connect() as connection:
            config.attributes["connection"] = connection
            command.upgrade(config, up_to)
    finally:
        engine.dispose()


def refuse_orphans(ctx: MigrationContext, *_: object, **_step: object) -> None:
    """Fail the revision just applied when a row points at nothing.

    Foreign keys are off while revisions run, so this is what holds them.
    Alembic calls it inside the revision's database transaction, which
    raising rolls back.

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
