# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What a write through the one path records, on a database the revisions made."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from typing import TYPE_CHECKING, Any
from uuid import uuid7

import pytest
from sqlalchemy import delete, insert, text
from sqlalchemy.exc import IntegrityError

from tests.fakes.clock import FakeWallClock
from tests.support.database import rows
from whatshisname.storage.changes import (
    EarlierRequestError,
    HistoryOfAnotherError,
    RequestAlreadySavedError,
    RequestIdReusedError,
    SentRequest,
    UnrecordedWriteError,
    record_change,
    wall_clock,
)
from whatshisname.storage.engines import open_for_revisions
from whatshisname.storage.tables import (
    CAMPAIGN,
    CAMPAIGN_VERSION,
    CHANGE,
    GENERATION,
    LOGIN_SESSION,
    USER,
    USER_VERSION,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from sqlalchemy import Executable

    from whatshisname.storage.changes import Write
    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium


def user(subject: str) -> dict[str, Any]:
    """A row for a user the login service knows by this subject."""
    return {"id": uuid7(), "issuer": "https://login.example", "subject": subject}


def add(database: Database, *users: dict[str, Any]) -> int | None:
    """Add users in one change of the notebook's own."""
    with record_change(database, user_id=None, campaign_id=None) as write:
        for each in users:
            write.add(USER, each)
    return write.number


def test_a_write_records_who_where_and_when_with_a_version(database: Database) -> None:
    anna, campaign_id = user("anna"), uuid7()
    first = add(database, anna)
    campaign = {"id": campaign_id, "name": "A", "archived": 0, "first_session_number": 1}

    clock = FakeWallClock()
    told = clock.next
    with record_change(database, user_id=anna["id"], campaign_id=campaign_id, clock=clock) as write:
        write.add(CAMPAIGN, campaign)

    assert (first, write.number) == (1, 2)
    assert rows(database, CHANGE)[1] == {
        "number": 2,
        "campaign_id": campaign_id,
        "user_id": anna["id"],
        "moment": told,
        "request_id": None,
        "request_fingerprint": None,
    }
    assert rows(database, CAMPAIGN) == [campaign]
    assert rows(database, CAMPAIGN_VERSION) == [{**campaign, "change_number": 2, "removed": 0}]


def test_a_user_is_never_changed_in_the_history_of_a_campaign(database: Database) -> None:
    with (
        pytest.raises(HistoryOfAnotherError, match="a user is in no campaign"),
        record_change(database, user_id=None, campaign_id=uuid7()) as write,
    ):
        write.add(USER, user("anna"))
    assert rows(database, USER) == rows(database, CHANGE) == []


@pytest.mark.parametrize("clock", [wall_clock, FakeWallClock()], ids=["the real", "the fake"])
def test_a_clock_tells_a_moment_in_utc(clock: Callable[[], datetime]) -> None:
    assert clock().utcoffset() == timedelta(0)


def test_the_moment_is_the_servers_unless_told_otherwise(database: Database) -> None:
    add(database, user("anna"))

    # A day is loose on purpose: which clock it was, not how long the write took.
    assert abs(rows(database, CHANGE)[0]["moment"] - datetime.now(UTC)) < timedelta(days=1)


def test_a_user_may_make_the_change_that_adds_them(database: Database) -> None:
    anna = user("anna")
    with record_change(database, user_id=anna["id"], campaign_id=None) as write:
        write.add(USER, anna)

    assert rows(database, CHANGE)[0]["user_id"] == anna["id"]


def test_a_change_leaves_the_rest_of_the_thing(database: Database) -> None:
    anna = user("anna")
    add(database, anna)
    with record_change(database, user_id=None, campaign_id=None) as write:
        write.change(USER, {"id": anna["id"], "subject": "anne"})

    changed = {**anna, "subject": "anne"}
    assert rows(database, USER) == [changed]
    assert rows(database, USER_VERSION)[-1] == {**changed, "change_number": 2, "removed": 0}


def test_what_is_changed_and_then_removed_was_what_it_was_before(database: Database) -> None:
    anna = user("anna")
    add(database, anna)
    with record_change(database, user_id=None, campaign_id=None) as write:
        write.change(USER, {"id": anna["id"], "subject": "anne"})
        write.remove(USER, {"id": anna["id"]})

    assert rows(database, USER_VERSION)[1:] == [{**anna, "change_number": 2, "removed": 1}]


def test_what_is_removed_keeps_its_versions_and_can_come_back(database: Database) -> None:
    anna = user("anna")
    add(database, anna)
    with record_change(database, user_id=None, campaign_id=None) as write:
        write.remove(USER, {"id": anna["id"]})
    after_removing = rows(database, USER)
    add(database, anna)

    assert after_removing == []
    assert rows(database, USER) == [anna]
    assert rows(database, USER_VERSION) == [
        {**anna, "change_number": 1, "removed": 0},
        {**anna, "change_number": 2, "removed": 1},
        {**anna, "change_number": 3, "removed": 0},
    ]


def test_a_thing_written_twice_has_one_version_as_the_change_left_it(database: Database) -> None:
    # As the sessions of one date trade places, through one that is free.
    anna, bram = user("anna"), user("bram")
    add(database, anna, bram)
    with record_change(database, user_id=None, campaign_id=None) as write:
        write.change(USER, {"id": anna["id"], "subject": "free"})
        write.change(USER, {"id": bram["id"], "subject": "anna"})
        write.change(USER, {"id": anna["id"], "subject": "bram"})

    assert rows(database, USER_VERSION)[1::2] == [
        {**anna, "subject": "bram", "change_number": 2, "removed": 0},
        {**bram, "subject": "anna", "change_number": 2, "removed": 0},
    ]


def nothing(_write: Write, _anna: dict[str, Any]) -> None:
    """Write nothing at all."""


def the_same(write: Write, anna: dict[str, Any]) -> None:
    """Write what is there already."""
    write.change(USER, anna)


def there_and_back(write: Write, anna: dict[str, Any]) -> None:
    """Change a thing and change it back."""
    write.change(USER, {**anna, "subject": "anne"})
    write.change(USER, anna)


def come_and_gone(write: Write, _anna: dict[str, Any]) -> None:
    """Add a thing and remove it."""
    bram = user("bram")
    write.add(USER, bram)
    write.remove(USER, bram)


def remove_what_is_not_there(write: Write, _anna: dict[str, Any]) -> None:
    """Remove a thing that does not exist."""
    write.remove(USER, {"id": uuid7()})


@pytest.mark.parametrize(
    "leave", [nothing, the_same, there_and_back, come_and_gone, remove_what_is_not_there]
)
def test_a_write_that_changes_nothing_records_no_change(
    database: Database, leave: Callable[[Write, dict[str, Any]], None]
) -> None:
    anna = user("anna")
    add(database, anna)

    with record_change(database, user_id=None, campaign_id=None) as write:
        leave(write, anna)

    assert write.number is None
    assert len(rows(database, CHANGE)) == 1
    assert len(rows(database, USER_VERSION)) == 1


def test_a_failure_undoes_the_write_and_its_number_goes_to_the_next(database: Database) -> None:
    anna = user("anna")
    with pytest.raises(IntegrityError, match="UNIQUE"):
        add(database, anna, anna)

    assert [rows(database, table) for table in (USER, USER_VERSION, CHANGE)] == [[], [], []]
    assert add(database, user("bram")) == 1


def test_a_change_by_nobody_known_is_refused_whole(database: Database) -> None:
    anna, nobody = user("anna"), uuid7()
    with (
        pytest.raises(IntegrityError, match="FOREIGN KEY"),
        record_change(database, user_id=nobody, campaign_id=None) as write,
    ):
        write.add(USER, anna)

    assert rows(database, USER) == []


def add_on_request(database: Database, by: dict[str, Any], request: SentRequest) -> None:
    """Add a user, on a request of a user who is there."""
    with record_change(database, user_id=by["id"], campaign_id=None, request=request) as write:
        write.add(USER, user(f"{len(rows(database, CHANGE))}"))


def test_a_change_keeps_what_recognises_its_request(database: Database) -> None:
    anna, request = user("anna"), SentRequest(uuid7(), b"a" * 32)
    add(database, anna)

    add_on_request(database, anna, request)

    change = rows(database, CHANGE)[-1]
    assert change["request_id"] == request.request_id
    assert change["request_fingerprint"] == request.fingerprint


@pytest.mark.parametrize(
    ("fingerprint", "refusal"),
    [(b"a" * 32, RequestAlreadySavedError), (b"b" * 32, RequestIdReusedError)],
    ids=["the same request", "another with its identifier"],
)
def test_a_request_whose_identifier_was_saved_writes_nothing(
    database: Database,
    fingerprint: bytes,
    refusal: type[EarlierRequestError],
) -> None:
    anna, request_id = user("anna"), uuid7()
    add(database, anna)
    add_on_request(database, anna, SentRequest(request_id, b"a" * 32))

    with pytest.raises(refusal) as refused:
        add_on_request(database, anna, SentRequest(request_id, fingerprint))

    assert refused.value.number == 2
    assert len(rows(database, CHANGE)) == 2


def test_two_users_may_use_one_request_identifier(database: Database) -> None:
    anna, bram, request = user("anna"), user("bram"), SentRequest(uuid7(), b"a" * 32)
    add(database, anna, bram)

    add_on_request(database, anna, request)
    add_on_request(database, bram, request)

    assert len(rows(database, CHANGE)) == 3


def test_a_request_whose_write_failed_is_not_remembered(database: Database) -> None:
    anna, request = user("anna"), SentRequest(uuid7(), b"a" * 32)
    add(database, anna)
    with (
        pytest.raises(IntegrityError, match="UNIQUE"),
        record_change(database, user_id=anna["id"], campaign_id=None, request=request) as write,
    ):
        write.add(USER, {**anna, "id": uuid7()})

    add_on_request(database, anna, request)

    assert len(rows(database, CHANGE)) == 2


def test_changing_what_is_not_there_is_an_error(database: Database) -> None:
    anna = user("anna")
    with (
        pytest.raises(LookupError, match="no such user"),
        record_change(database, user_id=None, campaign_id=None) as write,
    ):
        write.change(USER, anna)


def test_writers_at_once_are_numbered_in_the_order_they_commit(database: Database) -> None:
    # The clock is read while the write holds off every other one until it has
    # committed, so its readings are in the order of the commits.
    clock = FakeWallClock()
    first = clock.next
    together = Barrier(2)

    def write_many(name: str) -> list[int | None]:
        together.wait(timeout=30)
        numbers = []
        for turn in range(20):
            with record_change(database, user_id=None, campaign_id=None, clock=clock) as write:
                write.add(USER, user(f"{name} {turn}"))
            numbers.append(write.number)
        return numbers

    with ThreadPoolExecutor(2) as threads:
        given = [number for numbers in threads.map(write_many, "ab") for number in numbers]

    changes = rows(database, CHANGE)
    assert sorted(number or 0 for number in given) == list(range(1, 41))
    assert [change["number"] for change in changes] == list(range(1, 41))
    assert [change["moment"] for change in changes] == [
        first + timedelta(seconds=reading) for reading in range(40)
    ]


@pytest.mark.parametrize(
    "statement",
    [
        pytest.param(insert(USER).values(user("anna")), id="Core"),
        pytest.param(text('insert into "user" values (null, null, null)'), id="text"),
        pytest.param(text("INSERT OR REPLACE INTO user DEFAULT VALUES"), id="or replace"),
        pytest.param(text("UPDATE change SET user_id = null"), id="an update"),
        pytest.param(text("UPDATE OR IGNORE change SET user_id = null"), id="or ignore"),
        pytest.param(text("DELETE FROM user_version"), id="a delete"),
        pytest.param(text("WITH a AS (SELECT 1) DELETE FROM user"), id="after WITH"),
    ],
)
def test_a_write_past_the_path_is_refused(database: Database, statement: Executable) -> None:
    with (
        pytest.raises(UnrecordedWriteError, match="only through record_change"),
        record_change(database, user_id=None, campaign_id=None) as write,
    ):
        write.connection.execute(statement)


def test_a_string_sent_straight_to_the_driver_is_refused_too(database: Database) -> None:
    with (
        pytest.raises(UnrecordedWriteError, match="user is written only"),
        database.writer.begin() as connection,
    ):
        connection.exec_driver_sql("DELETE FROM user")


def test_a_table_outside_the_history_is_written_without_a_change(database: Database) -> None:
    with database.writer.begin() as connection:
        connection.execute(delete(LOGIN_SESSION))
        with pytest.raises(UnrecordedWriteError, match="generation is written only"):
            connection.execute(delete(GENERATION))


def test_a_revision_may_write_the_tables(database: Database, tmp_path: Path) -> None:
    add(database, user("anna"))
    engine = open_for_revisions(tmp_path / "notebook.db")
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql("UPDATE user SET issuer = 'https://new.example'")
    finally:
        engine.dispose()

    assert [row["issuer"] for row in rows(database, USER)] == ["https://new.example"]
