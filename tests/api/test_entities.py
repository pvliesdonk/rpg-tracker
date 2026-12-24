# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the routes that serve a campaign's entities.

That an unknown campaign is a 404 on every route is in
``test_conventions.py``.
"""

from typing import TYPE_CHECKING
from uuid import UUID, uuid7

import pytest

from tests.support.campaigns import add_another_campaign
from tests.support.database import rows
from whatshisname.api.entities import NO_SUCH_ENTITY
from whatshisname.api.reads import position_text
from whatshisname.storage.changes import SentRequest
from whatshisname.storage.entities import NewEntity, add_entity
from whatshisname.storage.reading import read_notebook
from whatshisname.storage.tables import LIST
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    import httpx2

    from whatshisname.storage.engines import Database

pytestmark = [pytest.mark.medium, pytest.mark.anyio]


def write_down(database: Database, campaign_id: UUID, title: str, summary: str = "") -> UUID:
    """Add an entity to the first list of a campaign, past the API."""
    lists = [each for each in rows(database, LIST) if each["campaign_id"] == campaign_id]
    added = add_entity(
        database,
        NewEntity(campaign_id, lists[0]["id"], title, summary),
        user_id=find_or_add_user(database, issuer="https://login.example.org", subject="a"),
        request=SentRequest(uuid7(), bytes(32)),
    )
    return added.entity_id


async def test_the_entities_come_whole_in_the_order_they_were_added(
    notebook: Database, notebook_client: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    stranger = write_down(notebook, campaign_id, "The hooded stranger", "Waits at the Old Mill")
    mill = write_down(notebook, campaign_id, "The Old Mill")
    write_down(notebook, add_another_campaign(notebook, 1), "Elsewhere")
    quests = rows(notebook, LIST)[0]["id"]
    with read_notebook(notebook) as reading:
        position = position_text(reading.position)

    response = await notebook_client.get(f"/api/campaigns/{campaign_id}/entities")

    assert response.status_code == 200
    assert response.json() == {
        "position": position,
        "data": [
            {
                "id": str(stranger),
                "list_id": str(quests),
                "title": "The hooded stranger",
                "summary": "Waits at the Old Mill",
            },
            {"id": str(mill), "list_id": str(quests), "title": "The Old Mill", "summary": ""},
        ],
    }


async def test_one_entity_comes_as_it_does_among_the_others(
    notebook: Database, notebook_client: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    write_down(notebook, campaign_id, "The hooded stranger")
    mill = write_down(notebook, campaign_id, "The Old Mill")
    address = f"/api/campaigns/{campaign_id}/entities"

    every, one = await notebook_client.get(address), await notebook_client.get(f"{address}/{mill}")

    assert one.status_code == 200
    assert one.json() == {"position": every.json()["position"], "data": every.json()["data"][1]}


async def test_an_entity_is_found_in_its_own_campaign_only(
    notebook: Database, notebook_client: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    elsewhere = write_down(notebook, add_another_campaign(notebook, 1), "Elsewhere")

    response = await notebook_client.get(f"/api/campaigns/{campaign_id}/entities/{elsewhere}")

    assert (response.status_code, response.json()["detail"]) == (404, NO_SUCH_ENTITY)
