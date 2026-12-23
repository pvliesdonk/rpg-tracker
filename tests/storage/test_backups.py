# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What a backup holds, and what is left when making one fails, on real files."""

from __future__ import annotations

import fcntl
import os
import signal
import sqlite3
import stat
import subprocess
import sys
import threading
from contextlib import closing
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from whatshisname.storage.backups import DamagedCopyError, find_unchanged_backup, make_backup
from whatshisname.storage.engines import open_database

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium

MOMENT = datetime(2026, 12, 23, 9, 5, 7, 42, tzinfo=UTC)
WAIT = 30.0


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "notebook.db"


@pytest.fixture
def database(path: Path) -> Iterator[Database]:
    """An open database whose writes each add one row to both tables, and 16 MB beside them."""
    with closing(open_database(path)) as opened:
        with opened.writer.begin() as connection:
            for table in ("one", "two"):
                connection.exec_driver_sql(f"CREATE TABLE {table} (id INTEGER PRIMARY KEY) STRICT")
            connection.exec_driver_sql("CREATE TABLE picture (data BLOB) STRICT")
            for _ in range(16):
                connection.exec_driver_sql("INSERT INTO picture VALUES (randomblob(1048576))")
        write(opened)
        yield opened


def write(database: Database) -> None:
    with database.writer.begin() as connection:
        for table in ("one", "two"):
            connection.exec_driver_sql(f"INSERT INTO {table} DEFAULT VALUES")


def rows(backup: Path) -> tuple[int, int]:
    """Count what a backup holds, opened as a file nobody may write to or beside."""
    backup.chmod(0o400)
    backup.parent.chmod(0o500)
    try:
        with closing(sqlite3.connect(f"{backup.as_uri()}?mode=ro", uri=True)) as connection:
            assert connection.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            one, two = connection.execute(
                "SELECT (SELECT count(*) FROM one), (SELECT count(*) FROM two)"
            ).fetchone()
            return one, two
    finally:
        backup.parent.chmod(0o700)


def backups_beside(path: Path) -> list[str]:
    return sorted(file.name for file in (path.parent / "backups").iterdir())


def test_a_backup_of_an_open_database_is_one_file_that_opens_by_itself(
    database: Database, path: Path
) -> None:
    write(database)

    backup = make_backup(path)

    assert backups_beside(path) == [backup.name]
    assert rows(backup) == (2, 2)


def test_a_backup_made_during_a_write_holds_none_of_it_and_does_not_stop_it(
    database: Database, path: Path
) -> None:
    with database.writer.begin() as connection:
        connection.exec_driver_sql("INSERT INTO one DEFAULT VALUES")
        backup = make_backup(path)
        connection.exec_driver_sql("INSERT INTO two DEFAULT VALUES")

    assert rows(backup) == (1, 1)
    assert rows(make_backup(path)) == (2, 2)


def test_writes_go_on_during_the_copy_and_the_copy_is_one_whole_state(
    database: Database, path: Path
) -> None:
    whole = path.stat().st_size + path.with_name("notebook.db-wal").stat().st_size
    copy = path.parent / "backups" / "unfinished.db"
    done = threading.Event()
    during = 0

    def copying() -> bool:
        """Whether SQLite has written some of the copy, and not yet all of it."""
        try:
            return 0 < copy.stat().st_size < 16 * 1048576
        except FileNotFoundError:
            return False

    def keep_writing() -> None:
        nonlocal during
        while not done.is_set():
            before = copying()
            write(database)
            during += before and copying()

    assert whole > 16 * 1048576
    writer = threading.Thread(target=keep_writing)
    writer.start()
    try:
        backup = make_backup(path)
    finally:
        done.set()
        writer.join(WAIT)

    assert during > 0
    one, two = rows(backup)
    assert one == two


def test_the_name_says_when_in_an_order_that_sorts_and_why(database: Database, path: Path) -> None:
    del database
    moments = [MOMENT, MOMENT + timedelta(microseconds=1), MOMENT + timedelta(hours=1)]

    made = [
        make_backup(path, now=lambda: moments[0]),
        make_backup(path, now=lambda: moments[1], mark="before-upgrade"),
        make_backup(path, now=lambda: moments[2]),
    ]

    assert [backup.name for backup in made] == [
        "notebook-2026-12-23T09-05-07.000042Z.db",
        "notebook-2026-12-23T09-05-07.000043Z-before-upgrade.db",
        "notebook-2026-12-23T10-05-07.000042Z.db",
    ]
    assert backups_beside(path) == [backup.name for backup in made]


def test_a_backup_is_never_replaced(database: Database, path: Path) -> None:
    first = make_backup(path, now=lambda: MOMENT)
    write(database)

    with pytest.raises(FileExistsError, match=first.name):
        make_backup(path, now=lambda: MOMENT)

    assert rows(first) == (1, 1)


def test_only_the_databases_own_user_can_read_a_backup(database: Database, path: Path) -> None:
    del database
    path.chmod(0o644)

    backup = make_backup(path)

    assert stat.S_IMODE(backup.stat().st_mode) == 0o600
    assert stat.S_IMODE(backup.parent.stat().st_mode) == 0o700


def test_a_killed_backup_leaves_no_finished_name_and_the_next_one_clears_up(
    database: Database, path: Path
) -> None:
    del database
    kept = make_backup(path)
    beside = path.parent / "backups" / "mine.txt"
    beside.touch()
    # Killed as late as can be: the copy is whole and has yet to get its name.
    program = (
        "import os, signal, sys; from pathlib import Path;"
        "from whatshisname.storage.backups import make_backup;"
        "Path.rename = lambda *_: os.kill(os.getpid(), signal.SIGKILL);"
        "make_backup(Path(sys.argv[1]))"
    )
    killed = subprocess.run([sys.executable, "-c", program, path], check=False)  # noqa: S603 -- a fixed command
    assert killed.returncode == -signal.SIGKILL
    assert backups_beside(path) == ["mine.txt", kept.name, "unfinished.db"]
    # What a kill during the copy itself would have left as well.
    (path.parent / "backups" / "unfinished.db-journal").touch()

    backup = make_backup(path)

    assert backups_beside(path) == ["mine.txt", kept.name, backup.name]


def test_a_copy_that_runs_out_of_room_leaves_nothing(database: Database, path: Path) -> None:
    del database
    # A limit on the size of a file stands in for a full disk.
    program = (
        "import resource, sys; from pathlib import Path;"
        "from whatshisname.storage.backups import make_backup;"
        "resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 20, 1 << 20));"
        "make_backup(Path(sys.argv[1]))"
    )

    failed = subprocess.run(  # noqa: S603 -- a fixed command
        [sys.executable, "-c", program, path], check=False, capture_output=True, text=True
    )

    assert failed.returncode == 1
    assert "sqlite3.OperationalError" in failed.stderr
    assert backups_beside(path) == []


def test_a_copy_of_a_damaged_database_is_no_backup(path: Path) -> None:
    with closing(open_database(path)) as opened, opened.writer.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE t (id INTEGER PRIMARY KEY) STRICT")
    with path.open("r+b") as file:
        # The page of the one table.
        file.seek(4096)
        file.write(b"\xff" * 4096)

    with pytest.raises(DamagedCopyError, match="may be damaged"):
        make_backup(path)

    assert backups_beside(path) == []


def test_a_locked_database_ends_the_backup(path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("whatshisname.storage.engines.BUSY_TIMEOUT_SECONDS", 0.05)
    with closing(sqlite3.connect(path, isolation_level=None)) as other:
        other.execute("CREATE TABLE t (id INTEGER PRIMARY KEY) STRICT")
        other.execute("BEGIN EXCLUSIVE")

        with pytest.raises(sqlite3.OperationalError, match="keeps it locked"):
            make_backup(path)

    assert backups_beside(path) == []


def test_a_second_backup_waits_for_the_first(database: Database, path: Path) -> None:
    # The lock stands in for a first backup, whose unfinished copy must stay.
    del database
    folder = path.parent / "backups"
    folder.mkdir()
    (folder / "unfinished.db").touch()
    made: list[Path] = []
    second = threading.Thread(target=lambda: made.append(make_backup(path)))
    first = os.open(folder, os.O_RDONLY)
    try:
        fcntl.flock(first, fcntl.LOCK_EX)
        second.start()
        # Time to go wrong in; on a slow machine this can only pass too easily.
        second.join(0.2)
        assert second.is_alive()
        assert backups_beside(path) == ["unfinished.db"]
    finally:
        os.close(first)

    second.join(WAIT)

    assert backups_beside(path) == [made[0].name]


def test_a_backup_of_what_the_database_still_holds_is_found(path: Path) -> None:
    with closing(open_database(path)) as opened, opened.writer.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE t (id INTEGER PRIMARY KEY) STRICT")
    older = make_backup(path, now=lambda: MOMENT, mark="why")
    newest = make_backup(path, mark="why")

    assert find_unchanged_backup(path, mark="why") == newest
    assert older != newest
    assert find_unchanged_backup(path, mark="other") is None


@pytest.mark.parametrize("place", [17, 20, 23, 28, 39, 44, 91, 5000])
def test_a_backup_that_differs_in_one_byte_is_not_found(path: Path, place: int) -> None:
    with closing(open_database(path)) as opened, opened.writer.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE t (id INTEGER PRIMARY KEY) STRICT")
    backup = make_backup(path, mark="why")
    changed = bytearray(backup.read_bytes())
    changed[place] ^= 1
    backup.write_bytes(changed)

    assert find_unchanged_backup(path, mark="why") is None


def test_no_backup_is_found_while_the_log_may_hold_more(path: Path) -> None:
    with closing(open_database(path)) as opened, opened.writer.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE t (id INTEGER PRIMARY KEY) STRICT")
    make_backup(path, mark="why")

    with closing(open_database(path)):
        assert find_unchanged_backup(path, mark="why") is None


def test_a_backup_that_cannot_be_read_is_not_found(path: Path) -> None:
    open_database(path).close()
    make_backup(path, mark="why").unlink()
    (path.parent / "backups" / "notebook-0-why.db").mkdir()

    assert find_unchanged_backup(path, mark="why") is None
