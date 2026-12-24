# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the server makes of the folder it is given, on real folders."""

from __future__ import annotations

import errno
import fcntl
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

from tests.support.database import read_generation
from tests.support.revisions import Revisions
from whatshisname.storage.data_folder import (
    DATABASE_NAME,
    DataFolderError,
    back_up_data_folder,
    open_data_folder,
)
from whatshisname.storage.folder_lock import FolderLock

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


def test_a_second_server_on_the_folder_is_refused_until_the_first_has_stopped(folder: Path) -> None:
    with closing(open_data_folder(folder)):
        before = read_generation(folder / DATABASE_NAME)
        with pytest.raises(DataFolderError, match="a server is already running on the folder"):
            open_data_folder(folder)

    start_and_stop(folder)

    # It would be another if the second one had taken the first for a crash.
    assert read_generation(folder / DATABASE_NAME) == before


def test_a_folder_something_else_has_gets_no_database(folder: Path) -> None:
    lock = FolderLock.take(folder)

    with pytest.raises(DataFolderError, match="or a command that needs it stopped"):
        open_data_folder(folder)

    lock.release()
    assert names(folder) == []


def test_the_database_of_a_running_server_can_be_backed_up(folder: Path) -> None:
    with closing(open_data_folder(folder)):
        backup = back_up_data_folder(folder)

    assert backup.exists()


def test_a_folder_that_cannot_be_locked_is_refused(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(_descriptor: int, _operation: int) -> None:
        raise OSError(errno.ENOLCK, "No locks available")

    # No file system here is without them, so the system's own call stands in.
    monkeypatch.setattr(fcntl, "flock", refuse)

    with pytest.raises(DataFolderError, match=r"cannot be locked.*No locks available"):
        open_data_folder(folder)

    assert names(folder) == []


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
def test_a_database_that_lost_its_generation_is_refused(folder: Path) -> None:
    start_and_stop(folder)
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as connection, connection:
        connection.execute("DELETE FROM generation")

    with pytest.raises(DataFolderError, match="cannot be used: No row was found"):
        open_data_folder(folder)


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
    def fail(_path: Path, _revisions: Path) -> None:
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


@pytest.fixture
def revisions(tmp_path: Path) -> Revisions:
    """Revisions of which the last makes a shelf."""
    made = Revisions(tmp_path)
    made.add_generation()
    made.add("op.execute('CREATE TABLE shelf (name TEXT NOT NULL) STRICT')")
    return made


ADD_A_PLACE = "op.add_column('shelf', sa.Column('place', sa.INTEGER))"
FAIL = "raise RuntimeError('stop')"


def write_a_shelf(folder: Path) -> None:
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as connection, connection:
        connection.execute("INSERT INTO shelf (name) VALUES ('top')")


def contents(path: Path) -> list[str]:
    with closing(sqlite3.connect(path)) as connection:
        return list(connection.iterdump())


def backups_in(folder: Path) -> list[Path]:
    return sorted((folder / "backups").glob("*"))


def start_and_fail(folder: Path, revisions: Revisions) -> str:
    with pytest.raises(DataFolderError) as failure:
        open_data_folder(folder, revisions.folder)
    return str(failure.value)


@pytest.fixture
def older(folder: Path, revisions: Revisions) -> list[str]:
    """What the folder's database holds, at the second revision and with a shelf."""
    open_data_folder(folder, revisions.folder).close()
    write_a_shelf(folder)
    return contents(folder / DATABASE_NAME)


def test_an_older_database_is_backed_up_and_brought_up_to_date(
    folder: Path, revisions: Revisions, older: list[str], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level("INFO", "whatshisname")
    revisions.add(ADD_A_PLACE)
    revisions.add("op.execute('UPDATE shelf SET place = 1')")

    open_data_folder(folder, revisions.folder).close()

    with closing(sqlite3.connect(folder / DATABASE_NAME)) as connection:
        assert connection.execute("SELECT * FROM shelf").fetchall() == [("top", 1)]
    (backup,) = backups_in(folder)
    assert backup.name.endswith("Z-before-upgrade.db")
    assert contents(backup) == older
    told = [record.getMessage() for record in caplog.records if record.name.startswith("whats")]
    assert "at revision 2 and this server needs 4" in told[0]
    assert str(backup) in told[1]
    assert told[2:] == ["the database is at revision 4 now"]


@pytest.mark.usefixtures("older")
def test_a_database_that_is_up_to_date_is_not_backed_up(folder: Path, revisions: Revisions) -> None:
    open_data_folder(folder, revisions.folder).close()

    assert names(folder) == [DATABASE_NAME]


def test_an_upgrade_that_fails_leaves_the_database_as_it_was_and_names_the_backup(
    folder: Path, revisions: Revisions, older: list[str]
) -> None:
    revisions.add(ADD_A_PLACE)
    revisions.add(FAIL)

    message = start_and_fail(folder, revisions)

    (backup,) = backups_in(folder)
    assert "from revision 2 to 4, and is as it was: RuntimeError: stop" in message
    assert str(backup) in message
    assert contents(folder / DATABASE_NAME) == older


@pytest.mark.usefixtures("older")
def test_a_start_that_keeps_failing_makes_one_backup(folder: Path, revisions: Revisions) -> None:
    revisions.add(FAIL)
    # In a rollback journal, as a backup is, so that the first try turns it into WAL.
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as connection:
        connection.execute("PRAGMA journal_mode = DELETE")

    said = {start_and_fail(folder, revisions) for _ in range(3)}

    assert len(said) == 1
    assert len(backups_in(folder)) == 1


@pytest.mark.usefixtures("older")
def test_a_database_changed_since_a_failure_is_backed_up_again(
    folder: Path, revisions: Revisions
) -> None:
    # As when the operator goes back to the older server for a while.
    revisions.add(FAIL)
    start_and_fail(folder, revisions)
    write_a_shelf(folder)

    start_and_fail(folder, revisions)

    _, second = backups_in(folder)
    assert contents(second) == contents(folder / DATABASE_NAME)


def test_the_backup_command_leaves_an_older_database_as_it_is(
    folder: Path, older: list[str]
) -> None:
    # Its revision is not one of the notebook's own either.
    before = (folder / DATABASE_NAME).read_bytes()

    backup = back_up_data_folder(folder)

    assert contents(backup) == older
    assert (folder / DATABASE_NAME).read_bytes() == before


def test_without_a_backup_nothing_is_upgraded(
    folder: Path, revisions: Revisions, older: list[str]
) -> None:
    revisions.add(ADD_A_PLACE)
    (folder / "backups").touch()

    assert "for want of a backup" in start_and_fail(folder, revisions)

    assert contents(folder / DATABASE_NAME) == older


def start_in_a_process(folder: Path, revisions: Revisions, first: str = "") -> int:
    program = (
        "import sys; from pathlib import Path;"
        "from whatshisname.storage.data_folder import open_data_folder;"
        f"{first}"
        "open_data_folder(Path(sys.argv[1]), Path(sys.argv[2])).close()"
    )
    return subprocess.run(  # noqa: S603 -- a fixed command
        [sys.executable, "-c", program, folder, revisions.folder], check=False
    ).returncode


def test_an_upgrade_killed_halfway_is_undone_and_done_again(
    folder: Path, revisions: Revisions, older: list[str]
) -> None:
    revisions.add(ADD_A_PLACE)
    revisions.add("import os, signal\nos.kill(os.getpid(), signal.SIGKILL)")
    assert start_in_a_process(folder, revisions) == -signal.SIGKILL
    assert contents(folder / DATABASE_NAME) == older
    (revisions.folder / "r4.py").unlink()

    open_data_folder(folder, revisions.folder).close()

    assert len(backups_in(folder)) == 1
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as connection:
        assert connection.execute("SELECT * FROM shelf").fetchall() == [("top", None)]


def test_an_upgrade_that_runs_out_of_room_is_undone(
    folder: Path, revisions: Revisions, older: list[str]
) -> None:
    revisions.add(ADD_A_PLACE)
    revisions.add("op.execute('INSERT INTO shelf VALUES (hex(randomblob(4000000)), 1)')")
    # A limit on the size of a file stands in for a full disk.
    limit = "import resource; resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 20, 1 << 20));"

    assert start_in_a_process(folder, revisions, first=limit) == 1

    assert len(backups_in(folder)) == 1
    assert contents(folder / DATABASE_NAME) == older
