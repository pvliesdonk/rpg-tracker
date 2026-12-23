# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""When a login session begins, is found and ends, and what the database keeps of it."""

import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from hashlib import sha256
from typing import TYPE_CHECKING, Any
from uuid import uuid7

import pytest
from sqlalchemy.exc import IntegrityError, OperationalError

from tests.fakes.clock import FakeWallClock
from tests.support.database import rows
from whatshisname.storage.engines import Database
from whatshisname.storage.login_sessions import LoginSession, LoginSessions
from whatshisname.storage.tables import CHANGE, LOGIN_SESSION
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from uuid import UUID

pytestmark = pytest.mark.medium

HOUR = timedelta(hours=1)
DAY = timedelta(days=1)


@pytest.fixture
def clock() -> FakeWallClock:
    return FakeWallClock()


@pytest.fixture
def login_sessions(database: Database, clock: FakeWallClock) -> LoginSessions:
    """Login sessions that end after ten hours without a request, and after a day."""
    return LoginSessions(database, idle=10 * HOUR, absolute=DAY, clock=clock)


@pytest.fixture
def alice(database: Database) -> UUID:
    """The user who logs in."""
    return find_or_add_user(database, issuer="https://login.example", subject="a1b2")


def only(database: Database) -> dict[str, Any]:
    """The one login session there is."""
    [row] = rows(database, LOGIN_SESSION)
    return dict(row)


def test_a_login_session_is_found_by_its_id(login_sessions: LoginSessions, alice: UUID) -> None:
    session_id = login_sessions.begin(user_id=alice, name="Alice")

    assert login_sessions.find(session_id) == LoginSession(user_id=alice, name="Alice")
    assert login_sessions.find("not-an-id") is None


def test_every_login_gets_a_fresh_unguessable_id(
    login_sessions: LoginSessions, alice: UUID
) -> None:
    first, second = (login_sessions.begin(user_id=alice, name="Alice") for _ in range(2))

    assert first != second
    # token_urlsafe(32): 43 characters of base64url, 256 bits.
    assert len(first) == len(second) == 43


def test_the_database_keeps_a_hash_of_the_id_and_no_change(
    database: Database, login_sessions: LoginSessions, clock: FakeWallClock, alice: UUID
) -> None:
    changes = rows(database, CHANGE)
    login = clock.next

    session_id = login_sessions.begin(user_id=alice, name="Alice")

    assert only(database) == {
        "id_hash": sha256(session_id.encode()).digest(),
        "user_id": alice,
        "name": "Alice",
        "began": login,
        "last_used": login,
    }
    assert rows(database, CHANGE) == changes


def test_a_login_session_is_a_recorded_users_and_its_error_does_not_say_whose(
    login_sessions: LoginSessions,
) -> None:
    with pytest.raises(IntegrityError, match="FOREIGN KEY") as failure:
        login_sessions.begin(user_id=uuid7(), name="Alice")

    params = failure.value.params
    assert isinstance(params, tuple)
    id_hash, user_id, name, *_ = params
    said = str(failure.value)
    assert name == "Alice"
    assert name not in said
    for value in (bytes(id_hash), bytes(user_id)):
        assert repr(value) not in said
        assert value.hex() not in said


def test_another_store_on_the_same_database_finds_it(
    database: Database, login_sessions: LoginSessions, clock: FakeWallClock, alice: UUID
) -> None:
    session_id = login_sessions.begin(user_id=alice, name="Alice")

    after_a_restart = LoginSessions(database, idle=10 * HOUR, absolute=DAY, clock=clock)

    assert after_a_restart.find(session_id) is not None


@pytest.mark.parametrize(
    ("passes", "found"),
    [
        pytest.param(10 * HOUR - timedelta(seconds=2), True, id="just inside the idle time"),
        pytest.param(10 * HOUR, False, id="the idle time"),
        pytest.param(-timedelta(seconds=30), True, id="set back a little"),
        pytest.param(-timedelta(minutes=2), False, id="set back"),
    ],
)
def test_an_unused_login_session_ends_by_the_clock(
    login_sessions: LoginSessions,
    clock: FakeWallClock,
    alice: UUID,
    passes: timedelta,
    found: bool,  # noqa: FBT001 -- pytest passes a parameter by name
) -> None:
    session_id = login_sessions.begin(user_id=alice, name="Alice")

    clock.next += passes

    assert (login_sessions.find(session_id) is not None) is found


def test_a_use_starts_the_idle_time_again_until_the_absolute_time(
    login_sessions: LoginSessions, clock: FakeWallClock, alice: UUID
) -> None:
    session_id = login_sessions.begin(user_id=alice, name="Alice")
    found = []
    for _ in range(3):
        clock.next += 8 * HOUR
        found.append(login_sessions.find(session_id) is not None)

    # The last is 24 hours after the login, eight after a use.
    assert found == [True, True, False]


def test_a_use_is_written_once_a_sixtieth_of_the_idle_time_has_passed(
    database: Database, login_sessions: LoginSessions, clock: FakeWallClock, alice: UUID
) -> None:
    login = clock.next
    session_id = login_sessions.begin(user_id=alice, name="Alice")

    clock.next = login + timedelta(minutes=9)
    login_sessions.find(session_id)
    after_nine_minutes = only(database)["last_used"]
    clock.next = login + timedelta(minutes=10)
    login_sessions.find(session_id)

    assert after_nine_minutes == login
    assert only(database)["last_used"] == login + timedelta(minutes=10)


def test_a_use_waits_for_no_write_and_is_written_by_a_later_request(
    database: Database, login_sessions: LoginSessions, clock: FakeWallClock, alice: UUID
) -> None:
    session_id = login_sessions.begin(user_id=alice, name="Alice")
    login = only(database)["last_used"]
    clock.next += HOUR

    with ThreadPoolExecutor(1) as other, database.writer.begin():
        # A use that waited would take the ten seconds a write may wait.
        found = other.submit(login_sessions.find, session_id).result(timeout=5)
    unwritten = only(database)["last_used"]
    login_sessions.find(session_id)

    assert found is not None
    assert unwritten == login
    assert only(database)["last_used"] > login


def test_a_use_that_cannot_be_written_is_logged_without_saying_whose(
    database: Database,
    login_sessions: LoginSessions,
    clock: FakeWallClock,
    alice: UUID,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.WARNING, logger="whatshisname.storage.login_sessions")
    session_id = login_sessions.begin(user_id=alice, name="Alice")
    clock.next += HOUR
    # The reader's connections refuse to write, as a full disk would.
    unwritable = Database(writer=database.reader, reader=database.reader)

    found = LoginSessions(unwritable, idle=10 * HOUR, absolute=DAY, clock=clock).find(session_id)

    assert found is not None
    [record] = caplog.records
    assert record.getMessage() == (
        "The use of a login session was not saved: "
        "(sqlite3.OperationalError) attempt to write a readonly database"
    )


def test_a_login_removes_the_ended_login_sessions_and_no_other(
    database: Database, login_sessions: LoginSessions, clock: FakeWallClock, alice: UUID
) -> None:
    login_sessions.begin(user_id=alice, name="Ended")
    clock.next += 9 * HOUR
    login_sessions.begin(user_id=alice, name="Live")
    clock.next += HOUR

    login_sessions.begin(user_id=alice, name="New")

    assert {row["name"] for row in rows(database, LOGIN_SESSION)} == {"Live", "New"}


def test_ending_a_login_session_removes_it_and_no_other(
    database: Database, login_sessions: LoginSessions, alice: UUID
) -> None:
    ended = login_sessions.begin(user_id=alice, name="Ended")
    login_sessions.begin(user_id=alice, name="Live")

    login_sessions.end(ended)
    login_sessions.end("not-an-id")

    assert login_sessions.find(ended) is None
    assert only(database)["name"] == "Live"


def test_a_login_session_that_cannot_be_removed_says_so(
    database: Database, login_sessions: LoginSessions, alice: UUID
) -> None:
    session_id = login_sessions.begin(user_id=alice, name="Alice")
    unwritable = LoginSessions(
        Database(writer=database.reader, reader=database.reader), idle=HOUR, absolute=DAY
    )

    with pytest.raises(OperationalError, match="readonly database"):
        unwritable.end(session_id)


def test_timeouts_longer_than_the_calendar_never_end_a_login_session(
    database: Database, alice: UUID
) -> None:
    longest = timedelta.max
    login_sessions = LoginSessions(database, idle=longest, absolute=longest)

    assert login_sessions.find(login_sessions.begin(user_id=alice, name="Alice")) is not None
