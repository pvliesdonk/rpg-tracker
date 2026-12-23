# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the server makes of the folder it is given, on real folders."""

from __future__ import annotations

import os
import re
import signal
import sqlite3
import subprocess
import sys
from contextlib import closing
from textwrap import dedent
from typing import TYPE_CHECKING

import pytest
from sqlalchemy.exc import OperationalError

from whatshisname.storage.data_folder import (
    DATABASE_NAME,
    DataFolderError,
    back_up_data_folder,
    open_data_folder,
)

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.medium


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """An empty data folder."""
    made = tmp_path / "data"
    made.mkdir()
    return made


def names(folder: Path) -> list[str]:
    return sorted(path.name for path in folder.iterdir())


def start_and_stop(folder: Path) -> None:
    open_data_folder(folder).close()


def test_an_empty_folder_gets_a_database(folder: Path) -> None:
    with closing(open_data_folder(folder)) as database, database.reader.connect() as connection:
        revisions = connection.exec_driver_sql("SELECT count(*) FROM alembic_version").scalar_one()

    assert revisions == 1
    assert names(folder) == [DATABASE_NAME]


def test_the_next_start_opens_the_same_database(folder: Path) -> None:
    with closing(open_data_folder(folder)) as database, database.writer.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE kept (text TEXT) STRICT")

    with closing(open_data_folder(folder)) as database, database.reader.connect() as connection:
        assert connection.exec_driver_sql("SELECT * FROM kept").fetchall() == []


def test_a_database_opens_whatever_is_beside_it(folder: Path) -> None:
    start_and_stop(folder)
    (folder / "backups").mkdir()

    start_and_stop(folder)

    assert names(folder) == ["backups", DATABASE_NAME]


def test_a_missing_folder_is_refused_and_not_made(tmp_path: Path) -> None:
    folder = tmp_path / "forgotten"

    with pytest.raises(DataFolderError, match=f"no folder {re.escape(str(folder))}"):
        open_data_folder(folder)

    assert not folder.exists()


@pytest.mark.parametrize(
    "left",
    [
        pytest.param("backups", id="the backups"),
        pytest.param("notebook.db-wal", id="the database's own log"),
        pytest.param("lost+found", id="a whole disk"),
    ],
)
def test_a_folder_whose_database_has_gone_is_refused(folder: Path, left: str) -> None:
    (folder / left).mkdir()

    with pytest.raises(DataFolderError, match=rf"has no database notebook\.db.*{re.escape(left)}"):
        open_data_folder(folder)

    assert names(folder) == [left]


def test_a_refusal_names_only_a_few_of_many_files(folder: Path) -> None:
    for number in range(6):
        (folder / f"file-{number}").touch()

    with pytest.raises(DataFolderError, match=r"file-4, \.\.\.\. If"):
        open_data_folder(folder)


def test_an_empty_database_file_is_refused_and_left_alone(folder: Path) -> None:
    (folder / DATABASE_NAME).touch()

    with pytest.raises(DataFolderError, match="is an empty file"):
        open_data_folder(folder)

    assert (folder / DATABASE_NAME).stat().st_size == 0


def test_a_file_that_is_no_database_is_refused(folder: Path) -> None:
    (folder / DATABASE_NAME).write_text("a shopping list, long enough to have a header" * 20)

    with pytest.raises(DataFolderError, match="cannot be used: file is not a database"):
        open_data_folder(folder)


def changed_by_a_newer_server(folder: Path) -> Path:
    """Make the folder's database as a newer server leaves it, not in WAL either."""
    start_and_stop(folder)
    path = folder / DATABASE_NAME
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("UPDATE alembic_version SET version_num = '9999'")
        connection.execute("PRAGMA journal_mode = DELETE")
    return path


def test_a_database_a_newer_server_has_changed_is_refused_and_left_alone(folder: Path) -> None:
    path = changed_by_a_newer_server(folder)
    before = path.read_bytes()

    with pytest.raises(DataFolderError, match=r"newer version .* 9999.* put back a backup"):
        open_data_folder(folder)

    assert path.read_bytes() == before
    assert names(folder) == [DATABASE_NAME]


def test_a_database_a_newer_server_has_changed_can_be_backed_up(folder: Path) -> None:
    changed_by_a_newer_server(folder)

    backup = back_up_data_folder(folder)

    with closing(sqlite3.connect(backup)) as connection:
        assert connection.execute("SELECT * FROM alembic_version").fetchall() == [("9999",)]


@pytest.mark.parametrize(
    "statement",
    [
        pytest.param("DROP TABLE alembic_version", id="without Alembic's table"),
        pytest.param("DELETE FROM alembic_version", id="with nothing in it"),
    ],
)
def test_a_database_the_notebook_did_not_make_is_refused(folder: Path, statement: str) -> None:
    start_and_stop(folder)
    with closing(sqlite3.connect(folder / DATABASE_NAME, isolation_level=None)) as connection:
        connection.execute(statement)

    with pytest.raises(DataFolderError, match="the notebook did not make it"):
        open_data_folder(folder)


@pytest.mark.skipif(os.geteuid() == 0, reason="root may write anywhere")
def test_a_folder_the_server_may_not_write_to_is_refused(folder: Path) -> None:
    folder.chmod(0o500)

    with pytest.raises(DataFolderError, match=rf"may not .* in the folder .*\(id {os.geteuid()}\)"):
        open_data_folder(folder)


@pytest.mark.skipif(os.geteuid() == 0, reason="root may write anywhere")
def test_a_database_the_server_may_not_write_to_is_refused(folder: Path) -> None:
    start_and_stop(folder)
    (folder / DATABASE_NAME).chmod(0o400)

    with pytest.raises(DataFolderError, match=rf"may not .* the database .*\(id {os.geteuid()}\)"):
        open_data_folder(folder)


def test_a_first_database_that_cannot_be_made_is_refused_without_the_statement(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(_path: Path) -> None:
        # As a full disk shows: SQLAlchemy's error around SQLite's.
        cause = sqlite3.OperationalError("database or disk is full")
        statement = "CREATE TABLE t"
        raise OperationalError(statement, None, cause)

    monkeypatch.setattr("whatshisname.storage.data_folder.make_database", fail)

    with pytest.raises(DataFolderError, match=r"cannot be used: database or disk is full$"):
        open_data_folder(folder)


def test_a_start_killed_while_making_the_first_database_is_made_up_for(
    folder: Path, tmp_path: Path
) -> None:
    revisions = tmp_path / "revisions"
    revisions.mkdir()
    # Killed in the second, so that what the first one made is there to find.
    (revisions / "r1.py").write_text(
        dedent("""
            from alembic import op
            revision = "1"
            down_revision = None
            def upgrade():
                op.execute("CREATE TABLE half (id INTEGER PRIMARY KEY) STRICT")
        """)
    )
    (revisions / "r2.py").write_text(
        dedent("""
            import os, signal
            revision = "2"
            down_revision = "1"
            def upgrade():
                os.kill(os.getpid(), signal.SIGKILL)
        """)
    )
    program = (
        "import sys; from pathlib import Path;"
        "from whatshisname.storage.revisions import make_database;"
        "make_database(Path(sys.argv[1]), Path(sys.argv[2]))"
    )
    killed = subprocess.run(  # noqa: S603 -- a fixed command
        [sys.executable, "-c", program, folder / DATABASE_NAME, revisions], check=False
    )
    assert killed.returncode == -signal.SIGKILL
    assert names(folder) != []
    assert DATABASE_NAME not in names(folder)

    start_and_stop(folder)

    assert names(folder) == [DATABASE_NAME]


def test_a_backup_of_a_folder_is_made_beside_its_database(folder: Path) -> None:
    start_and_stop(folder)

    backup = back_up_data_folder(folder)

    assert backup.parent == folder / "backups"
    # Nothing of SQLite's stays behind, with no server to clean it up.
    assert names(folder) == ["backups", DATABASE_NAME]


def test_a_missing_folder_is_not_backed_up_and_not_made(tmp_path: Path) -> None:
    folder = tmp_path / "forgotten"

    with pytest.raises(DataFolderError, match="no folder"):
        back_up_data_folder(folder)

    assert not folder.exists()


def test_a_folder_without_a_database_is_not_backed_up_and_stays_a_first_start(
    folder: Path,
) -> None:
    with pytest.raises(DataFolderError, match=r"has no database notebook\.db"):
        back_up_data_folder(folder)

    assert names(folder) == []


def test_an_empty_database_file_is_not_backed_up(folder: Path) -> None:
    (folder / DATABASE_NAME).touch()

    with pytest.raises(DataFolderError, match="is an empty file"):
        back_up_data_folder(folder)

    assert names(folder) == [DATABASE_NAME]


def test_a_backup_that_fails_says_why(folder: Path) -> None:
    (folder / DATABASE_NAME).write_text("a shopping list, long enough to have a header" * 20)

    with pytest.raises(DataFolderError, match=r"no backup .* was made: file is not a database"):
        back_up_data_folder(folder)

    assert names(folder / "backups") == []
