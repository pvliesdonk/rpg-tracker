# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The one form of an identifier, of a moment and of a date, and what SQLite refuses."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta, timezone
from typing import TYPE_CHECKING
from uuid import UUID

import pytest
from sqlalchemy import MetaData, Table, create_engine, insert, select
from sqlalchemy.exc import IntegrityError, OperationalError, StatementError

from whatshisname.storage.tables import METADATA
from whatshisname.storage.values import date_column, identifier_column, moment_column

if TYPE_CHECKING:
    from collections.abc import Iterator

    from sqlalchemy import Connection

pytestmark = pytest.mark.small

VALUES = Table(
    "value",
    MetaData(naming_convention=METADATA.naming_convention),
    identifier_column("id"),
    moment_column("moment"),
    sqlite_strict=True,
)
DATES = Table(
    "day",
    MetaData(naming_convention=METADATA.naming_convention),
    date_column("date"),
    sqlite_strict=True,
)
ID = UUID("0198f0c2-7b1a-7c3d-8e4f-5a6b7c8d9e0f")
MOMENT = datetime(2026, 12, 23, 20, 14, 7, 312000, tzinfo=UTC)
TEXT = "2026-12-23T20:14:07.312Z"


@pytest.fixture
def connection() -> Iterator[Connection]:
    """A connection to a database in memory that has the tables."""
    engine = create_engine("sqlite://")
    with engine.connect() as opened:
        VALUES.create(opened)
        DATES.create(opened)
        yield opened
    engine.dispose()


def test_both_are_stored_in_their_form_and_read_back(connection: Connection) -> None:
    connection.execute(insert(VALUES).values(id=ID, moment=MOMENT))

    stored = connection.exec_driver_sql("SELECT id, moment FROM value").one()
    assert tuple(stored) == (ID.bytes, TEXT)
    assert tuple(connection.execute(select(VALUES)).one()) == (ID, MOMENT)


@pytest.mark.parametrize(
    "moment",
    [
        pytest.param(MOMENT.astimezone(timezone(timedelta(hours=1))), id="another time zone"),
        pytest.param(MOMENT.replace(microsecond=312999), id="finer than a millisecond"),
    ],
)
def test_every_moment_gets_the_one_form(connection: Connection, moment: datetime) -> None:
    connection.execute(insert(VALUES).values(id=ID, moment=moment))

    assert connection.exec_driver_sql("SELECT moment FROM value").scalar() == TEXT


def test_every_millisecond_passes_the_check(connection: Connection) -> None:
    # SQLite works a moment out in floating point and may round it.
    start = MOMENT.replace(microsecond=0)
    moments = [start + timedelta(milliseconds=passed) for passed in range(1000)]

    connection.execute(insert(VALUES), [{"id": ID, "moment": moment} for moment in moments])

    assert list(connection.scalars(select(VALUES.c.moment))) == moments


def test_a_moment_without_a_time_zone_is_refused(connection: Connection) -> None:
    row = insert(VALUES).values(id=ID, moment=MOMENT.replace(tzinfo=None))

    with pytest.raises(StatementError, match="without a time zone"):
        connection.execute(row)


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("2026-12-23 20:14:07.312Z", id="a space"),
        pytest.param("2026-12-23T20:14:07Z", id="no milliseconds"),
        pytest.param("2026-12-23T20:14:07.312+00:00", id="an offset"),
        pytest.param("2026-02-30T20:14:07.312Z", id="no such day"),
        # What strftime answers null to, which a CHECK with = would let through.
        pytest.param("yesterday", id="no moment"),
    ],
)
def test_sqlite_refuses_a_moment_in_another_form(connection: Connection, text: str) -> None:
    with pytest.raises(IntegrityError, match="ck_value_moment"):
        connection.exec_driver_sql("INSERT INTO value VALUES (?, ?)", (ID.bytes, text))


def test_sqlite_refuses_the_word_now_for_a_moment(connection: Connection) -> None:
    with pytest.raises(OperationalError, match="non-deterministic"):
        connection.exec_driver_sql("INSERT INTO value VALUES (?, 'now')", (ID.bytes,))


def test_sqlite_refuses_an_identifier_of_another_length(connection: Connection) -> None:
    with pytest.raises(IntegrityError, match="ck_value_id"):
        connection.exec_driver_sql("INSERT INTO value VALUES (?, ?)", (ID.bytes[:15], TEXT))


def test_a_date_is_stored_as_its_text_and_read_back(connection: Connection) -> None:
    connection.execute(insert(DATES).values(date=date(2026, 12, 3)))

    assert connection.exec_driver_sql("SELECT date FROM day").scalar() == "2026-12-03"
    assert connection.scalar(select(DATES.c.date)) == date(2026, 12, 3)


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("2026-12-3", id="a digit short"),
        pytest.param(TEXT, id="a moment"),
        pytest.param("2026-02-30", id="no such day"),
        # What strftime answers null to, which a CHECK with = would let through.
        pytest.param("yesterday", id="no date"),
    ],
)
def test_sqlite_refuses_a_date_in_another_form(connection: Connection, text: str) -> None:
    with pytest.raises(IntegrityError, match="ck_day_date"):
        connection.exec_driver_sql("INSERT INTO day VALUES (?)", (text,))
