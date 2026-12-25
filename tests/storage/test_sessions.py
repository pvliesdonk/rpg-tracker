# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the database holds of a campaign's sessions, whoever writes them."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date
from typing import TYPE_CHECKING
from uuid import UUID, uuid7

import pytest
from sqlalchemy.exc import IntegrityError

from tests.support.campaigns import add_another_campaign, add_session
from tests.support.database import rows
from whatshisname.storage.engines import open_database
from whatshisname.storage.revisions import apply_revisions
from whatshisname.storage.tables import CHANGE, ENTITY, ENTITY_VERSION, SESSION, SESSION_VERSION

if TYPE_CHECKING:
    from pathlib import Path

    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium

TONIGHT = date(2026, 12, 23)


def test_a_session_is_stored_with_its_version(database: Database) -> None:
    campaign_id = add_another_campaign(database)

    session_id = add_session(database, campaign_id, on=TONIGHT)

    session = {
        "id": session_id,
        "campaign_id": campaign_id,
        "date": TONIGHT,
        "title": None,
        "place": 1,
    }
    number = rows(database, CHANGE)[-1]["number"]
    assert rows(database, SESSION) == [session]
    assert rows(database, SESSION_VERSION) == [{**session, "change_number": number, "removed": 0}]


def test_two_sessions_of_a_campaign_share_a_date_but_not_a_place(database: Database) -> None:
    campaign_id, another = add_another_campaign(database), add_another_campaign(database)
    add_session(database, campaign_id, on=TONIGHT, place=1)
    add_session(database, campaign_id, on=TONIGHT, place=2)
    add_session(database, another, on=TONIGHT, place=1)

    with pytest.raises(IntegrityError, match=r"session\.date, session\.place"):
        add_session(database, campaign_id, on=TONIGHT, place=2)

    assert len(rows(database, SESSION)) == 3


def test_a_database_from_before_sessions_keeps_what_it_has(tmp_path: Path) -> None:
    path = tmp_path / "older.db"
    apply_revisions(path, up_to="0008")
    anna, campaign, quests, stranger = (uuid7() for _ in range(4))
    entity = (stranger.bytes, campaign.bytes, quests.bytes, "The hooded stranger", "", None, 0)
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
        ):
            places = ", ".join("?" * len(row))
            older.execute(f"INSERT INTO {table} VALUES ({places})", row)  # noqa: S608 -- the names above
    with closing(open_database(path)) as database:
        before = [rows(database, table) for table in (CHANGE, ENTITY, ENTITY_VERSION)]

    apply_revisions(path)

    with closing(open_database(path)) as database:
        assert [rows(database, table) for table in (CHANGE, ENTITY, ENTITY_VERSION)] == before
        session_id: UUID = add_session(database, campaign, on=TONIGHT)
        assert [each["id"] for each in rows(database, SESSION)] == [session_id]
