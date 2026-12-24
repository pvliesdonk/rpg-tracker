# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""When the database gets a new generation, on a real file."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING

import pytest
from sqlalchemy.exc import NoResultFound

from tests.support.database import read_generation
from whatshisname.storage.engines import Database, open_database
from whatshisname.storage.folder_lock import FolderLock
from whatshisname.storage.generation import ServedDatabase, note_start
from whatshisname.storage.revisions import apply_revisions, make_database

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.medium


@pytest.fixture
def path(tmp_path: Path) -> Path:
    """A database no server has run on yet."""
    made = tmp_path / "notebook.db"
    make_database(made)
    return made


def start(path: Path) -> ServedDatabase:
    return note_start(open_database(path), path, FolderLock.take(path.parent))


def stop_uncleanly(served: ServedDatabase) -> None:
    """Let go of the file as a process that ends does, without what a clean stop adds."""
    Database(writer=served.writer, reader=served.reader).close()
    # The system does that one: a server that is killed keeps no lock.
    served.lock.release()


def change_by_hand(path: Path, statement: str) -> None:
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute(statement)


def test_each_new_database_has_a_generation_of_its_own(path: Path, tmp_path: Path) -> None:
    other = tmp_path / "other.db"
    make_database(other)

    assert len(read_generation(path)) == 16
    assert read_generation(path) != read_generation(other)


def test_a_first_start_and_one_after_a_clean_stop_keep_the_generation(
    path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    before = read_generation(path)

    for _ in range(2):
        start(path).close()

    assert read_generation(path) == before
    assert caplog.messages == []


def test_each_start_after_a_stop_that_was_not_clean_renews_the_generation(
    path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    seen = [read_generation(path)]
    stop_uncleanly(start(path))

    for _ in range(2):
        stop_uncleanly(start(path))
        seen.append(read_generation(path))

    assert len(set(seen)) == 3
    assert len(caplog.messages) == 2
    assert caplog.messages[0].startswith("the server did not stop cleanly last time")


def test_a_clean_stop_after_a_renewal_keeps_the_new_generation(path: Path) -> None:
    stop_uncleanly(start(path))
    start(path).close()
    renewed = read_generation(path)

    start(path).close()

    assert read_generation(path) == renewed


def test_the_first_start_after_the_upgrade_that_brings_generations_is_a_clean_one(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    older = tmp_path / "older.db"
    apply_revisions(older, up_to="0002")
    apply_revisions(older)
    before = read_generation(older)

    start(older).close()

    assert read_generation(older) == before
    assert caplog.messages == []


def test_closing_twice_leaves_the_marker_of_a_server_started_since(path: Path) -> None:
    # serve closes the database once more after the application has.
    first = start(path)
    first.close()
    second = start(path)
    before = read_generation(path)

    first.close()
    stop_uncleanly(second)
    start(path).close()

    assert read_generation(path) != before


def test_a_marker_that_cannot_be_cleared_does_not_hold_up_the_stop(
    path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    served = start(path)
    change_by_hand(path, "DROP TABLE generation")

    served.close()

    (told,) = caplog.messages
    assert told.endswith("will say that it did not: no such table: generation")
    assert list(path.parent.iterdir()) == [path]


def test_a_start_that_cannot_be_noted_fails_and_leaves_nothing_open(path: Path) -> None:
    change_by_hand(path, "DELETE FROM generation")

    with pytest.raises(NoResultFound):
        start(path)

    assert list(path.parent.iterdir()) == [path]
