# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the one place that opens the database promises, on a real file."""

from __future__ import annotations

import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, ProgrammingError

from whatshisname.storage.engines import (
    OLDEST_SQLITE,
    UnusableSqliteError,
    open_database,
    open_for_revisions,
    open_for_the_disk,
    write_without_waiting,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from sqlalchemy import Engine

    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "notebook.db"


@pytest.fixture
def database(path: Path) -> Iterator[Database]:
    """An open database with one table, ``word``, that holds one row."""
    opened = open_database(path)
    with opened.writer.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE word (text TEXT) STRICT")
        connection.exec_driver_sql("INSERT INTO word VALUES ('first')")
    yield opened
    opened.close()


@pytest.fixture(params=["writer", "reader"])
def engine(request: pytest.FixtureRequest, database: Database) -> Engine:
    return {"writer": database.writer, "reader": database.reader}[request.param]


@pytest.mark.parametrize(
    ("pragma", "value"),
    [
        pytest.param("foreign_keys", 1, id="foreign keys enforced"),
        pytest.param("journal_mode", "wal", id="WAL"),
        pytest.param("synchronous", 1, id="synchronous NORMAL"),
        pytest.param("busy_timeout", 10_000, id="ten seconds for a lock"),
    ],
)
def test_every_connection_carries_the_setting(
    engine: Engine, pragma: str, value: int | str
) -> None:
    # Two held at once, so that the second is one the pool had to make.
    with closing(engine.raw_connection()) as one, closing(engine.raw_connection()) as other:
        read = [held.cursor().execute(f"PRAGMA {pragma}").fetchone() for held in (one, other)]

    assert read == [(value,), (value,)]


@pytest.mark.parametrize(
    ("open_engine", "differs"),
    [
        pytest.param(open_for_revisions, {"foreign_keys": 0}, id="foreign keys off for revisions"),
        pytest.param(open_for_the_disk, {"synchronous": 2}, id="FULL for the disk"),
    ],
)
def test_an_engine_for_one_purpose_is_the_writer_but_for_one_setting(
    path: Path, open_engine: Callable[[Path], Engine], differs: dict[str, int]
) -> None:
    writer = {"foreign_keys": 1, "journal_mode": "wal", "synchronous": 1, "busy_timeout": 10_000}
    engine = open_engine(path)
    try:
        with closing(engine.raw_connection()) as held:
            read = {
                pragma: held.cursor().execute(f"PRAGMA {pragma}").fetchone()[0] for pragma in writer
            }
    finally:
        engine.dispose()

    assert read == writer | differs


def test_a_revision_holds_off_writes_from_its_first_read(path: Path) -> None:
    engine = open_for_revisions(path)
    try:
        with (
            closing(sqlite3.connect(path, timeout=0)) as other,
            engine.begin() as connection,
        ):
            connection.exec_driver_sql("SELECT 1")

            with pytest.raises(sqlite3.OperationalError, match="database is locked"):
                other.execute("BEGIN IMMEDIATE")
    finally:
        engine.dispose()


def test_a_failing_statement_does_not_say_what_it_was_given(database: Database, path: Path) -> None:
    given = {"subject": "a1b2-c3d4"}
    statement = text("SELECT * FROM nowhere WHERE subject = :subject")
    for_one_purpose = [open_for_revisions(path), open_for_the_disk(path)]
    said = []
    for engine in (database.writer, database.reader, *for_one_purpose):
        with engine.begin() as connection, pytest.raises(OperationalError) as failure:
            connection.execute(statement, given)
        said.append(str(failure.value))
    for engine in for_one_purpose:
        engine.dispose()

    assert len(said) == 4
    assert all("no such table: nowhere" in each for each in said)
    assert not any(given["subject"] in each for each in said)


def test_the_way_to_begin_rests_on_sqlite3s_legacy_mode(engine: Engine) -> None:
    # When Python removes the mode this fails: decision record 0011 then needs
    # another way to begin with IMMEDIATE.
    with closing(engine.raw_connection()) as held:
        connection = held.driver_connection
        assert isinstance(connection, sqlite3.Connection)
        assert connection.autocommit == sqlite3.LEGACY_TRANSACTION_CONTROL
        assert connection.isolation_level is None


def test_a_write_holds_off_other_writes_from_its_first_read(database: Database, path: Path) -> None:
    with (
        closing(sqlite3.connect(path, timeout=0)) as other,
        database.writer.begin() as connection,
    ):
        connection.exec_driver_sql("SELECT text FROM word")

        with pytest.raises(sqlite3.OperationalError, match="database is locked"):
            other.execute("BEGIN IMMEDIATE")


def test_a_read_sees_one_state_and_neither_waits_for_a_write_nor_blocks_it(
    database: Database,
) -> None:
    count = "SELECT count(*) FROM word"
    with database.reader.begin() as read:
        with database.writer.begin() as write:
            write.exec_driver_sql("INSERT INTO word VALUES ('second')")
            before_the_commit = read.exec_driver_sql(count).scalar()
        after_the_commit = read.exec_driver_sql(count).scalar()
    with database.reader.begin() as next_read:
        afterwards = next_read.exec_driver_sql(count).scalar()

    assert (before_the_commit, after_the_commit, afterwards) == (1, 1, 2)


def test_the_reader_refuses_a_write(database: Database) -> None:
    with (
        database.reader.begin() as connection,
        pytest.raises(OperationalError, match="attempt to write a readonly database"),
    ):
        connection.exec_driver_sql("INSERT INTO word VALUES ('second')")


def test_a_write_that_does_not_wait_fails_at_once_and_leaves_the_others_waiting(
    database: Database,
) -> None:
    def write() -> None:
        with write_without_waiting(database) as connection:
            connection.exec_driver_sql("INSERT INTO word VALUES ('second')")

    with ThreadPoolExecutor(1) as other, database.writer.begin():
        # One that waited would take ten seconds.
        failure = other.submit(write).exception(timeout=5)
    write()
    # Two held at once: the pool's idle ones, the one that did not wait among them.
    with (
        closing(database.writer.raw_connection()) as one,
        closing(database.writer.raw_connection()) as two,
    ):
        timeouts = [held.cursor().execute("PRAGMA busy_timeout").fetchone() for held in (one, two)]

    assert isinstance(failure, OperationalError)
    assert "database is locked" in str(failure)
    assert timeouts == [(10_000,), (10_000,)]


def test_a_connection_that_breaks_while_it_does_not_wait_is_replaced(database: Database) -> None:
    def write_while_it_breaks() -> None:
        with write_without_waiting(database) as connection:
            broken = connection.connection.driver_connection
            assert isinstance(broken, sqlite3.Connection)
            broken.close()
            connection.exec_driver_sql("INSERT INTO word VALUES ('second')")

    with pytest.raises(ProgrammingError, match="closed database"):
        write_while_it_breaks()

    with closing(database.writer.raw_connection()) as held:
        assert held.cursor().execute("PRAGMA busy_timeout").fetchone() == (10_000,)


def test_closing_leaves_the_one_file(database: Database, path: Path) -> None:
    database.close()

    assert list(path.parent.iterdir()) == [path]


def test_an_older_sqlite_is_refused_before_a_file_is_made(
    path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sqlite3, "sqlite_version_info", (3, 46, 1))
    monkeypatch.setattr(sqlite3, "sqlite_version", "3.46.1")
    needed = re.escape(".".join(map(str, OLDEST_SQLITE)))

    with pytest.raises(UnusableSqliteError, match=rf"SQLite 3\.46\.1; .* {needed} or later"):
        open_database(path)

    assert not path.exists()


def test_a_database_without_a_write_ahead_log_is_refused() -> None:
    # SQLite answers the same way, with the mode it kept, on a file system that
    # lacks what the log needs; a database in memory is one to be had anywhere.
    with pytest.raises(UnusableSqliteError, match=r"write-ahead log .* stays memory"):
        open_database(Path(":memory:"))


@pytest.mark.parametrize("refused", [0, 1], ids=["the writer's", "the reader's"])
def test_a_connection_whose_foreign_keys_stay_off_is_refused(
    path: Path, monkeypatch: pytest.MonkeyPatch, refused: int
) -> None:
    # A real way to get there: with autocommit off a connection opens inside a
    # database transaction, where the pragma does nothing and says nothing.
    connect: Callable[..., sqlite3.Connection] = sqlite3.dbapi2.connect
    made: list[sqlite3.Connection] = []

    def connect_with_one_in_a_transaction(*args: object, **settings: object) -> sqlite3.Connection:
        if len(made) == refused:
            settings["autocommit"] = False
        made.append(connect(*args, **settings))
        return made[-1]

    monkeypatch.setattr(sqlite3.dbapi2, "connect", connect_with_one_in_a_transaction)

    with pytest.raises(UnusableSqliteError, match="does not turn foreign keys on"):
        open_database(path)

    # None is left open: a closed connection refuses to work.
    assert len(made) == refused + 1
    for connection in made:
        with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
            connection.execute("SELECT 1")
