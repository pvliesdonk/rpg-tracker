# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What is in place, and what is kept, after a backup was put back, on real files."""

from __future__ import annotations

import shutil
import sqlite3
import stat
import subprocess
import sys
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.support.database import read_generation
from whatshisname.storage.data_folder import (
    DATABASE_NAME,
    DataFolderError,
    back_up_data_folder,
    open_data_folder,
)
from whatshisname.storage.folder_lock import FolderLock
from whatshisname.storage.login_sessions import LoginSessions
from whatshisname.storage.restore import Restored, RestoreError, restore_backup
from whatshisname.storage.revisions import apply_revisions
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from collections.abc import Callable

pytestmark = pytest.mark.medium

ISSUER = "https://login.example.invalid"


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A data folder no server has run on yet."""
    made = tmp_path / "data"
    made.mkdir()
    return made


@pytest.fixture
def backup(folder: Path) -> Path:
    """A backup of a running server with one user, logged in; two more came since."""
    with closing(open_data_folder(folder)) as database:
        user_id = find_or_add_user(database, issuer=ISSUER, subject="before")
        LoginSessions(database, idle=timedelta(7), absolute=timedelta(7)).begin(
            user_id=user_id, name="Alice"
        )
        made = back_up_data_folder(folder)
        find_or_add_user(database, issuer=ISSUER, subject="after")
        find_or_add_user(database, issuer=ISSUER, subject="last")
    return made


BEFORE = ["before"]
AFTER = ["after", "before", "last"]


def users(database: Path) -> list[str]:
    """Who is in a database, which is read where nothing else touches it."""
    with closing(sqlite3.connect(database)) as connection:
        found = connection.execute("SELECT subject FROM user ORDER BY subject").fetchall()
    return [subject for (subject,) in found]


def names(folder: Path) -> list[str]:
    return sorted(path.name for path in folder.iterdir())


def ask(database: Path, question: str) -> object:
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(question).fetchone()[0]


def leave_as_a_killed_server_does(folder: Path) -> None:
    """Have the last changes in the write-ahead log only, beside the database."""
    elsewhere = folder.parent / "elsewhere"
    elsewhere.mkdir()
    database = folder / DATABASE_NAME
    copy = elsewhere / DATABASE_NAME
    shutil.copy(database, copy)
    with closing(sqlite3.connect(copy)) as connection:
        connection.execute("PRAGMA wal_autocheckpoint = 0")
        connection.execute("DELETE FROM user WHERE subject = 'last'")
        connection.execute("INSERT INTO user VALUES (randomblob(16), ?, 'in the log')", (ISSUER,))
        connection.commit()
        # While it is open, so that SQLite does not tidy up first.
        for file in elsewhere.iterdir():
            shutil.copy(file, folder / file.name)
    shutil.rmtree(elsewhere)


IN_THE_LOG = ["after", "before", "in the log"]


def overwrite_a_page(database: Path) -> bytes:
    """What a database holds with a page of a table lost, which only a check of it all shows."""
    # Not simply the last page: that can be one of the schema, which every read needs.
    page = ask(database, "SELECT rootpage FROM sqlite_schema WHERE name = 'entity_version'")
    size = ask(database, "PRAGMA page_size")
    assert isinstance(page, int)
    assert isinstance(size, int)
    whole = database.read_bytes()
    return whole[: (page - 1) * size] + b"\xff" * size + whole[page * size :]


def test_the_backup_is_put_in_place_and_the_replaced_database_kept(
    folder: Path, backup: Path
) -> None:
    before = backup.read_bytes()

    restored = restore_backup(folder, backup)

    assert users(folder / DATABASE_NAME) == BEFORE
    assert restored.replaced is not None
    assert restored == Restored(backup, restored.replaced, is_damaged=False)
    assert restored.replaced.name.endswith("-before-restore.db")
    assert users(restored.replaced) == AFTER
    assert backup.read_bytes() == before
    assert names(folder) == ["backups", DATABASE_NAME]
    assert names(folder / "backups") == sorted([backup.name, restored.replaced.name])


def test_a_restore_can_be_taken_back(folder: Path, backup: Path) -> None:
    replaced = restore_backup(folder, backup).replaced
    assert replaced is not None

    restore_backup(folder, replaced)

    assert users(folder / DATABASE_NAME) == AFTER


def test_a_name_alone_is_a_file_in_the_backups(folder: Path, backup: Path) -> None:
    assert restore_backup(folder, Path(backup.name)).backup == backup


def test_every_login_session_ends_and_the_generation_is_new(folder: Path, backup: Path) -> None:
    assert ask(backup, "SELECT count(*) FROM login_session") == 1

    restore_backup(folder, backup)

    database = folder / DATABASE_NAME
    assert ask(database, "SELECT count(*) FROM login_session") == 0
    assert read_generation(database) != read_generation(backup)


def test_the_start_after_a_restore_takes_nothing_for_a_crash(
    folder: Path, backup: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # The backup says that a server is running: it was made beside one.
    assert ask(backup, "SELECT server_running FROM generation") == 1
    restore_backup(folder, backup)
    before = read_generation(folder / DATABASE_NAME)

    open_data_folder(folder).close()

    assert read_generation(folder / DATABASE_NAME) == before
    assert caplog.messages == []


def test_what_a_killed_server_left_in_its_log_is_kept_and_not_mixed_in(
    folder: Path, backup: Path
) -> None:
    leave_as_a_killed_server_does(folder)
    assert (folder / f"{DATABASE_NAME}-wal").stat().st_size > 0

    replaced = restore_backup(folder, backup).replaced

    assert users(folder / DATABASE_NAME) == BEFORE
    assert replaced is not None
    assert users(replaced) == IN_THE_LOG


@pytest.mark.parametrize("revision", ["0002", "0003"])
def test_a_backup_from_before_a_table_the_restore_writes_is_brought_up_to_date_at_the_start(
    folder: Path, backup: Path, tmp_path: Path, revision: str
) -> None:
    # 0003 brings the generation, 0004 the login sessions.
    older = tmp_path / "older.db"
    apply_revisions(older, up_to=revision)

    restore_backup(folder, older)

    assert ask(folder / DATABASE_NAME, "SELECT version_num FROM alembic_version") == revision
    open_data_folder(folder).close()
    assert len(read_generation(folder / DATABASE_NAME)) == 16
    assert any(name.endswith("-before-upgrade.db") for name in names(backup.parent))


def test_a_database_that_is_gone_can_be_put_back(folder: Path, backup: Path) -> None:
    (folder / DATABASE_NAME).unlink()

    restored = restore_backup(folder, backup)

    assert restored == Restored(backup, None, is_damaged=False)
    assert users(folder / DATABASE_NAME) == BEFORE


def test_a_backup_from_elsewhere_makes_an_empty_folder_a_notebook(
    backup: Path, tmp_path: Path
) -> None:
    # As on a new machine.
    new = tmp_path / "new"
    new.mkdir()

    restore_backup(new, backup)

    assert users(new / DATABASE_NAME) == BEFORE


@pytest.mark.parametrize(
    "damaged",
    [
        pytest.param(lambda _: b"", id="empty"),
        pytest.param(lambda _: b"a shopping list" * 1000, id="no database"),
        pytest.param(lambda database: database.read_bytes()[:-5000], id="cut off"),
        pytest.param(overwrite_a_page, id="one page overwritten"),
    ],
)
def test_a_damaged_database_is_kept_as_it_is_and_replaced(
    folder: Path, backup: Path, damaged: Callable[[Path], bytes]
) -> None:
    database = folder / DATABASE_NAME
    damage = damaged(database)
    database.write_bytes(damage)

    restored = restore_backup(folder, backup)

    assert restored.is_damaged
    assert restored.replaced is not None
    # Not among the backups: it is none.
    assert restored.replaced.parent == folder
    assert restored.replaced.name.endswith("-damaged.db")
    assert restored.replaced.read_bytes() == damage
    assert users(database) == BEFORE
    assert names(backup.parent) == [backup.name]


def test_a_database_a_newer_server_has_changed_can_be_replaced(folder: Path, backup: Path) -> None:
    # The way back to an earlier build.
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as connection, connection:
        connection.execute("UPDATE alembic_version SET version_num = '9999'")

    replaced = restore_backup(folder, backup).replaced

    assert replaced is not None
    assert ask(replaced, "SELECT version_num FROM alembic_version") == "9999"
    open_data_folder(folder).close()


def test_a_log_without_its_database_is_kept_and_not_mixed_in(folder: Path, backup: Path) -> None:
    leave_as_a_killed_server_does(folder)
    log = (folder / f"{DATABASE_NAME}-wal").read_bytes()
    (folder / DATABASE_NAME).unlink()

    replaced = restore_backup(folder, backup).replaced

    assert users(folder / DATABASE_NAME) == BEFORE
    assert replaced is not None
    assert replaced.name.endswith("-damaged.db-wal")
    assert replaced.read_bytes() == log


def test_only_the_user_it_runs_as_can_read_the_database_it_puts_in_place(
    folder: Path, backup: Path
) -> None:
    restore_backup(folder, backup)

    assert stat.S_IMODE((folder / DATABASE_NAME).stat().st_mode) == 0o600


def test_nothing_is_put_back_while_a_server_runs(folder: Path, backup: Path) -> None:
    with (
        closing(open_data_folder(folder)),
        pytest.raises(DataFolderError, match="a server is already running"),
    ):
        restore_backup(folder, backup)

    assert users(folder / DATABASE_NAME) == AFTER
    # And the folder is free again after a refusal, and after a restore.
    for _ in range(2):
        restore_backup(folder, backup)
    FolderLock.take(folder).release()


def test_nothing_is_put_back_while_another_program_has_the_database_open(
    folder: Path, backup: Path
) -> None:
    database = folder / DATABASE_NAME
    with closing(sqlite3.connect(database)) as other:
        other.execute("SELECT * FROM user").fetchall()
        with pytest.raises(RestoreError, match=r"another program has the database .* open"):
            restore_backup(folder, backup)

    assert users(database) == AFTER


def make_unusable(backup: Path, how: str) -> None:
    if how == "damaged":
        backup.write_bytes(overwrite_a_page(backup))
    elif how == "not a database":
        backup.write_text("a shopping list, long enough to have a header" * 20)
    elif how == "part of one":
        backup.with_name(f"{backup.name}-wal").write_bytes(b"the last changes")
    elif how == "missing":
        backup.unlink()
    else:
        with closing(sqlite3.connect(backup)) as connection, connection:
            connection.execute(how)


@pytest.mark.parametrize(
    ("how", "told"),
    [
        ("damaged", "was not put back: it is damaged: "),
        ("not a database", "file is not a database"),
        ("part of one", "is not whole by itself"),
        ("missing", "there is no file"),
        ("UPDATE alembic_version SET version_num = '9999'", "a newer version of the server"),
        ("DROP TABLE alembic_version", "the notebook did not make it"),
    ],
)
def test_a_backup_that_cannot_be_used_is_refused_before_anything_changes(
    folder: Path, backup: Path, how: str, told: str
) -> None:
    database = (folder / DATABASE_NAME).read_bytes()
    make_unusable(backup, how)
    given = {file: file.read_bytes() for file in backup.parent.iterdir()}

    with pytest.raises(RestoreError, match=told):
        restore_backup(folder, backup)

    assert (folder / DATABASE_NAME).read_bytes() == database
    assert {file: file.read_bytes() for file in backup.parent.iterdir()} == given
    assert names(folder) == ["backups", DATABASE_NAME]


def test_a_backup_that_was_cut_off_is_refused_and_stays(folder: Path, backup: Path) -> None:
    # Even one that is whole: the next backup removes a file of that name.
    unfinished = backup.rename(backup.with_name("unfinished.db"))

    with pytest.raises(RestoreError, match="is no backup: it was still being made"):
        restore_backup(folder, unfinished)

    assert unfinished.exists()
    assert users(folder / DATABASE_NAME) == AFTER


def test_a_present_database_that_cannot_be_backed_up_is_not_replaced(
    folder: Path, backup: Path, tmp_path: Path
) -> None:
    elsewhere = Path(shutil.copy(backup, tmp_path / "copy.db"))
    shutil.rmtree(folder / "backups")
    (folder / "backups").touch()

    with pytest.raises(RestoreError, match="File exists"):
        restore_backup(folder, elsewhere)

    assert users(folder / DATABASE_NAME) == AFTER
    assert names(folder) == ["backups", DATABASE_NAME]


def run(program: str, *arguments: Path) -> subprocess.CompletedProcess[str]:
    first = "import sys; from pathlib import Path; from whatshisname.storage import restore\n"
    return subprocess.run(  # noqa: S603 -- a fixed command
        [sys.executable, "-c", first + program, *arguments],
        check=False,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize("larger", ["the backup", "the present database"])
def test_a_restore_without_room_leaves_the_database_as_it_was(
    folder: Path, backup: Path, larger: str
) -> None:
    enlarged = folder / DATABASE_NAME if larger == "the present database" else backup
    with closing(sqlite3.connect(enlarged)) as connection, connection:
        connection.execute("CREATE TABLE large AS SELECT randomblob(2000000) AS data")
    before = users(folder / DATABASE_NAME)

    # A limit on the size of a file stands in for a full disk.
    ended = run(
        "import resource; resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 20, 1 << 20))\n"
        "restore.restore_backup(Path(sys.argv[1]), Path(sys.argv[2]))",
        folder,
        backup,
    )

    assert "RestoreError" in ended.stderr
    assert users(folder / DATABASE_NAME) == before
    assert names(folder) == ["backups", DATABASE_NAME]
    assert names(folder / "backups") == [backup.name]


KILLED_AT_EACH_STEP = """
import os, shutil, signal, sys
from pathlib import Path
from whatshisname.storage.restore import restore_backup

original, tries, backup = (Path(argument) for argument in sys.argv[1:])
STEPS = {"open", "os.rename", "os.remove", "shutil.copyfile", "sqlite3.connect"}

def restore_until(step, folder):
    seen = 0
    def count(event, _arguments):
        nonlocal seen
        # The files read by imports are no steps.
        if event in STEPS and str(folder) in repr(_arguments):
            seen += 1
            if seen == step:
                os.kill(os.getpid(), signal.SIGKILL)
    sys.addaudithook(count)
    restore_backup(folder, backup)

step = 0
while True:
    step += 1
    folder = tries / f"{step:03}"
    shutil.copytree(original, folder)
    child = os.fork()
    if not child:
        restore_until(step, folder)
        os._exit(0)
    _, status = os.waitpid(child, 0)
    if status == 0:
        break
    if os.WTERMSIG(status) != signal.SIGKILL:
        sys.exit("a restore failed")
"""
"""Restores a copy of the folder again and again, killed one step later each time."""


@pytest.mark.parametrize("is_damaged", [False, True])
def test_a_restore_killed_at_any_step_leaves_the_old_database_or_the_new(
    folder: Path, backup: Path, tmp_path: Path, *, is_damaged: bool
) -> None:
    leave_as_a_killed_server_does(folder)
    if is_damaged:
        (folder / DATABASE_NAME).write_bytes(b"a shopping list" * 1000)
    tries = tmp_path / "tries"
    tries.mkdir()
    given = Path(shutil.copy(backup, tmp_path / backup.name))

    ended = run(KILLED_AT_EACH_STEP, folder, tries, given)

    assert ended.returncode == 0, ended.stderr
    # Looking at a database has SQLite tidy up its log, so the restore that
    # follows gets each folder as it was left.
    untouched = tmp_path / "untouched"
    shutil.copytree(tries, untouched)
    left = [what_is_left(killed / DATABASE_NAME) for killed in sorted(tries.iterdir())]
    # Each once, in this order: the old one, for a while none, the new one.
    order = ["damaged", "gone", "new"] if is_damaged else ["old", "new"]
    assert list(dict.fromkeys(left)) == order
    assert left == sorted(left, key=order.index)
    for killed in untouched.iterdir():
        # Nothing a killed one leaves is in the way of the next.
        restore_backup(killed, given)
        assert what_is_left(killed / DATABASE_NAME) == "new"
        assert not list(killed.glob("*.restoring*"))


def what_is_left(database: Path) -> str:
    """Tell which database is in place, and that it is whole."""
    if not database.exists():
        return "gone"
    try:
        found = users(database)
    except sqlite3.DatabaseError:
        return "damaged"
    if found == IN_THE_LOG:
        return "old"
    assert found == BEFORE
    assert ask(database, "SELECT count(*) FROM login_session") == 0
    assert ask(database, "SELECT server_running FROM generation") == 0
    return "new"


def test_a_restore_waits_for_a_backup_being_made(folder: Path, backup: Path) -> None:
    # A second opening of the folder has the lock, as a backup in another process
    # would, and lets go only once the restore asks for it.
    program = (
        "import fcntl, os\n"
        "held = os.open(Path(sys.argv[1]) / 'backups', os.O_RDONLY)\n"
        "fcntl.flock(held, fcntl.LOCK_EX)\n"
        "taken = []\n"
        "real = fcntl.flock\n"
        "def flock(descriptor, operation):\n"
        "    if not operation & fcntl.LOCK_NB:\n"
        "        taken.append((Path(sys.argv[1]) / 'notebook.db').stat().st_ino)\n"
        "        os.close(held)\n"
        "    real(descriptor, operation)\n"
        "fcntl.flock = flock\n"
        "before = (Path(sys.argv[1]) / 'notebook.db').stat().st_ino\n"
        "restore.restore_backup(Path(sys.argv[1]), Path(sys.argv[2]))\n"
        "assert taken == [before]"
    )

    ended = run(program, folder, backup)

    assert ended.returncode == 0, ended.stderr
