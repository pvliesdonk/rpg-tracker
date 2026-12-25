# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of what the database holds of an entry, whoever writes it."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date
from typing import TYPE_CHECKING
from uuid import UUID, uuid7

import pytest
from sqlalchemy.exc import IntegrityError

from tests.support.campaigns import (
    add_another_campaign,
    add_entity_in,
    add_entry,
    add_session,
)
from tests.support.database import rows
from whatshisname.storage.changes import record_change
from whatshisname.storage.engines import open_database
from whatshisname.storage.revisions import apply_revisions
from whatshisname.storage.tables import (
    CHANGE,
    ENTITY,
    ENTITY_VERSION,
    ENTRY,
    ENTRY_VERSION,
    SESSION,
    SESSION_VERSION,
)

if TYPE_CHECKING:
    from pathlib import Path

    from sqlalchemy import Table

    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium

TONIGHT = date(2026, 12, 23)


@pytest.fixture
def campaign_id(database: Database) -> UUID:
    """A campaign with a list."""
    return add_another_campaign(database, 1)


def test_an_entry_is_stored_with_its_version(database: Database, campaign_id: UUID) -> None:
    mill = add_entity_in(database, campaign_id)
    session_id = add_session(database, campaign_id, on=TONIGHT)
    typed = "  The wheel turns.\r\n\r\nNobody is *there*. \n"

    entry_id = add_entry(database, campaign_id, entity_id=mill, session_id=session_id, text=typed)

    entry = {
        "id": entry_id,
        "campaign_id": campaign_id,
        "entity_id": mill,
        "session_id": session_id,
        "text": typed,
    }
    number = rows(database, CHANGE)[-1]["number"]
    assert rows(database, ENTRY) == [entry]
    assert rows(database, ENTRY_VERSION) == [{**entry, "change_number": number, "removed": 0}]


@pytest.mark.parametrize(
    ("of_an_entity", "refused_by"),
    [
        pytest.param(True, r"entry\.entity_id, entry\.session_id", id="an entity's journal"),
        pytest.param(False, r"entry\.campaign_id, entry\.session_id", id="the campaign's own"),
    ],
)
def test_a_journal_has_one_entry_for_a_session(
    database: Database, campaign_id: UUID, *, of_an_entity: bool, refused_by: str
) -> None:
    mill, stranger = (add_entity_in(database, campaign_id) for _ in range(2))
    tonight, later = (add_session(database, campaign_id, on=TONIGHT, place=n) for n in (1, 2))
    journal = mill if of_an_entity else None
    for entity_id, session_id in (
        (mill, tonight),
        (stranger, tonight),
        (None, tonight),
        (journal, later),
    ):
        add_entry(database, campaign_id, entity_id=entity_id, session_id=session_id, text="Seen.")

    with pytest.raises(IntegrityError, match=refused_by):
        add_entry(database, campaign_id, entity_id=journal, session_id=tonight, text="Again.")

    assert [each["text"] for each in rows(database, ENTRY)] == ["Seen."] * 4


@pytest.mark.parametrize("elsewhere", ["entity", "session"])
def test_an_entry_is_in_the_campaign_of_its_entity_and_its_session(
    database: Database, campaign_id: UUID, elsewhere: str
) -> None:
    another = add_another_campaign(database, 1)
    entity_id = add_entity_in(database, another if elsewhere == "entity" else campaign_id)
    session_id = add_session(
        database, another if elsewhere == "session" else campaign_id, on=TONIGHT
    )

    with pytest.raises(IntegrityError, match="FOREIGN KEY"):
        add_entry(database, campaign_id, entity_id=entity_id, session_id=session_id, text="Seen.")

    assert rows(database, ENTRY) == []


@pytest.mark.parametrize("named", [ENTITY, SESSION], ids=["entity", "session"])
def test_what_an_entry_names_cannot_be_removed(
    database: Database, campaign_id: UUID, named: Table
) -> None:
    mill = add_entity_in(database, campaign_id)
    session_id = add_session(database, campaign_id, on=TONIGHT)
    add_entry(database, campaign_id, entity_id=mill, session_id=session_id, text="Seen.")
    [thing] = rows(database, named)

    with (
        pytest.raises(IntegrityError, match="FOREIGN KEY"),
        record_change(database, user_id=None, campaign_id=campaign_id) as write,
    ):
        write.remove(named, {"id": thing["id"]})

    assert rows(database, named) == [thing]


def test_a_database_from_before_entries_keeps_what_it_has(tmp_path: Path) -> None:
    path = tmp_path / "older.db"
    apply_revisions(path, up_to="0009")
    anna, campaign, quests, stranger, tonight = (uuid7() for _ in range(5))
    entity = (stranger.bytes, campaign.bytes, quests.bytes, "The hooded stranger", "", None, 0)
    session = (tonight.bytes, campaign.bytes, "2026-12-23", None, 1)
    with closing(sqlite3.connect(path)) as older, older:
        for table, row in (
            ("user", (anna.bytes, "https://login.example.org", "a")),
            (
                "change",
                (1, campaign.bytes, anna.bytes, "2026-12-23T20:14:07.312Z", b"r" * 16, b"f" * 32),
            ),
            ("campaign", (campaign.bytes, "The Salt Road", 0, 1)),
            ("list", (quests.bytes, campaign.bytes, "Quests", 1, 1, 0)),
            ("entity", entity),
            ("entity_version", (*entity, 1, 0)),
            ("session", session),
            ("session_version", (*session, 1, 0)),
        ):
            places = ", ".join("?" * len(row))
            older.execute(f"INSERT INTO {table} VALUES ({places})", row)  # noqa: S608 -- the names above
    kept = (CHANGE, ENTITY, ENTITY_VERSION, SESSION, SESSION_VERSION)
    with closing(open_database(path)) as database:
        before = [rows(database, table) for table in kept]

    apply_revisions(path)

    with closing(open_database(path)) as database:
        assert [rows(database, table) for table in kept] == before
        assert rows(database, ENTRY) == []
        add_entry(database, campaign, entity_id=stranger, session_id=tonight, text="Asked.")
        assert [each["entity_id"] for each in rows(database, ENTRY)] == [stranger]
