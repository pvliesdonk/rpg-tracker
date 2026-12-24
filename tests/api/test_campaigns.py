# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the routes that serve the campaigns and their lists.

That an unknown campaign is a 404 on every route is in
``test_conventions.py``.
"""

from typing import TYPE_CHECKING
from uuid import UUID, uuid7

import pytest

from tests.support.database import rows
from whatshisname.api.reads import position_text
from whatshisname.storage.changes import record_change
from whatshisname.storage.reading import read_notebook
from whatshisname.storage.tables import CAMPAIGN, LIST

if TYPE_CHECKING:
    import httpx2

    from whatshisname.storage.engines import Database

pytestmark = [pytest.mark.medium, pytest.mark.anyio]


@pytest.fixture
def campaign_id(notebook: Database) -> UUID:
    """The identifier of the first campaign."""
    [campaign] = rows(notebook, CAMPAIGN)
    found: UUID = campaign["id"]
    return found


@pytest.fixture
def position(notebook: Database) -> str:
    """The position of the notebook as the fixtures leave it."""
    with read_notebook(notebook) as reading:
        return position_text(reading.position)


def add_another_campaign(database: Database, *places: int) -> UUID:
    """Add a campaign that has a list at each place, named after it."""
    campaign_id = uuid7()
    with record_change(database, user_id=None, campaign_id=campaign_id) as write:
        write.add(
            CAMPAIGN,
            {"id": campaign_id, "name": "Another", "archived": 1, "first_session_number": 40},
        )
        for place in places:
            write.add(
                LIST,
                {
                    "id": uuid7(),
                    "campaign_id": campaign_id,
                    "name": f"List {place}",
                    "place": place,
                    "has_checkbox": 0,
                    "archived": 1,
                },
            )
    return campaign_id


async def test_the_campaigns_come_whole_in_the_order_they_were_made(
    notebook: Database, notebook_client: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    another = add_another_campaign(notebook)
    response = await notebook_client.get("/api/campaigns")
    assert response.status_code == 200
    assert response.json()["data"] == [
        {
            "id": str(campaign_id),
            "name": "The Salt Road",
            "archived": False,
            "first_session_number": 1,
        },
        {"id": str(another), "name": "Another", "archived": True, "first_session_number": 40},
    ]


async def test_a_campaign_comes_with_its_position(
    notebook_client: httpx2.AsyncClient, campaign_id: UUID, position: str
) -> None:
    response = await notebook_client.get(f"/api/campaigns/{campaign_id}")
    assert response.status_code == 200
    assert response.json() == {
        "position": position,
        "data": {
            "id": str(campaign_id),
            "name": "The Salt Road",
            "archived": False,
            "first_session_number": 1,
        },
    }


async def test_the_lists_come_with_what_each_has(
    notebook: Database, notebook_client: httpx2.AsyncClient, campaign_id: UUID, position: str
) -> None:
    quests = next(each for each in rows(notebook, LIST) if each["place"] == 1)
    answer = (await notebook_client.get(f"/api/campaigns/{campaign_id}/lists")).json()
    assert answer["position"] == position
    assert answer["data"][0] == {
        "id": str(quests["id"]),
        "name": "Quests",
        "place": 1,
        "has_checkbox": True,
        "archived": False,
    }
    assert len(answer["data"]) == 5


async def test_the_lists_are_the_campaigns_own_in_the_order_of_their_places(
    notebook: Database, notebook_client: httpx2.AsyncClient
) -> None:
    another = add_another_campaign(notebook, 3, 1, 2)
    answer = (await notebook_client.get(f"/api/campaigns/{another}/lists")).json()
    assert [each["name"] for each in answer["data"]] == ["List 1", "List 2", "List 3"]
