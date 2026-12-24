# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The campaign the notebook makes itself, and what records it."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from uuid import uuid7

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError

from tests.support.database import rows
from whatshisname.storage.campaigns import NoCampaignNameError, make_first_campaign
from whatshisname.storage.changes import record_change
from whatshisname.storage.tables import (
    CAMPAIGN,
    CAMPAIGN_VERSION,
    CHANGE,
    LIST,
    LIST_VERSION,
)

if TYPE_CHECKING:
    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium


def without_ids(row: dict[str, Any]) -> dict[str, Any]:
    """A row without the identifiers, which differ in every notebook."""
    return {name: value for name, value in row.items() if name not in {"id", "campaign_id"}}


def test_the_first_campaign_has_its_name_and_five_lists(database: Database) -> None:
    make_first_campaign(database, "The Salt Road")

    [campaign] = rows(database, CAMPAIGN)
    assert without_ids(campaign) == {
        "name": "The Salt Road",
        "archived": 0,
        "first_session_number": 1,
    }
    lists = rows(database, LIST)
    assert {each["campaign_id"] for each in lists} == {campaign["id"]}
    assert [without_ids(each) for each in sorted(lists, key=lambda each: each["place"])] == [
        {"name": name, "place": place, "has_checkbox": has_checkbox, "archived": 0}
        for place, name, has_checkbox in [
            (1, "Quests", 1),
            (2, "Places", 0),
            (3, "People & things", 0),
            (4, "Lore & rumours", 0),
            (5, "Loot", 1),
        ]
    ]


def test_it_is_one_change_of_the_notebooks_own_in_the_campaigns_history(
    database: Database,
) -> None:
    make_first_campaign(database, "The Salt Road")

    [campaign] = rows(database, CAMPAIGN)
    [change] = rows(database, CHANGE)
    assert (change["campaign_id"], change["user_id"]) == (campaign["id"], None)
    recorded = {"change_number": change["number"], "removed": 0}
    assert rows(database, CAMPAIGN_VERSION) == [{**campaign, **recorded}]
    assert rows(database, LIST_VERSION) == [{**each, **recorded} for each in rows(database, LIST)]


@pytest.mark.parametrize("name", ["Another", None])
def test_where_there_is_a_campaign_nothing_happens(database: Database, name: str | None) -> None:
    make_first_campaign(database, "The Salt Road")

    make_first_campaign(database, name)

    assert [each["name"] for each in rows(database, CAMPAIGN)] == ["The Salt Road"]
    assert len(rows(database, LIST)) == 5
    assert len(rows(database, CHANGE)) == 1


def test_without_a_campaign_and_a_name_nothing_is_written(database: Database) -> None:
    with pytest.raises(NoCampaignNameError):
        make_first_campaign(database, None)

    assert rows(database, CHANGE) == []


def test_one_that_is_cut_off_leaves_nothing_and_is_made_whole_the_next_time(
    database: Database,
) -> None:
    class CutOffError(Exception):
        """Stands for what ends the server between two statements."""

    def cut_off(_connection: object, _cursor: object, statement: str, *_: object) -> None:
        if statement.startswith("INSERT INTO list_version"):
            raise CutOffError

    event.listen(database.writer, "before_cursor_execute", cut_off)
    with pytest.raises(CutOffError):
        make_first_campaign(database, "The Salt Road")
    event.remove(database.writer, "before_cursor_execute", cut_off)
    left = [rows(database, table) for table in (CAMPAIGN, LIST, CHANGE)]

    make_first_campaign(database, "The Salt Road")

    assert left == [[], [], []]
    assert len(rows(database, LIST)) == 5


def test_no_change_touches_a_campaign_other_than_its_own(database: Database) -> None:
    make_first_campaign(database, "The Salt Road")
    [campaign] = rows(database, CAMPAIGN)
    [quests, *_] = rows(database, LIST)

    for table, row in ((CAMPAIGN, campaign), (LIST, quests)):
        for another in (uuid7(), None):
            with (
                pytest.raises(IntegrityError, match="FOREIGN KEY"),
                record_change(database, user_id=None, campaign_id=another) as write,
            ):
                write.change(table, {"id": row["id"], "name": "Renamed"})

    assert len(rows(database, CHANGE)) == 1
