# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the route that serves a campaign's sessions.

The rules of their order, their numbers and the 20 hours are in
``tests/domain/test_sessions.py``.
"""

from datetime import UTC, date, datetime
from typing import TYPE_CHECKING

import pytest

from tests.fakes.clock import FakeWallClock
from tests.support.campaigns import add_another_campaign, add_session
from whatshisname.api.reads import position_text
from whatshisname.storage.changes import record_change
from whatshisname.storage.reading import read_notebook
from whatshisname.storage.sessions import SessionStart, start_session
from whatshisname.storage.tables import SESSION
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    import httpx2

    from whatshisname.storage.engines import Database

pytestmark = [pytest.mark.medium, pytest.mark.anyio]


async def test_the_sessions_come_in_order_and_only_the_latest_says_when_an_entry_asks(
    notebook: Database, notebook_client: httpx2.AsyncClient
) -> None:
    campaign_id = add_another_campaign(notebook)
    # The latest by its date is neither the one added last nor the one started last.
    tonight = add_session(
        notebook,
        campaign_id,
        on=date(2026, 12, 23),
        clock=FakeWallClock(datetime(2026, 12, 23, 20, 14, 7, 312000, tzinfo=UTC)),
    )
    a_week_ago = add_session(
        notebook,
        campaign_id,
        on=date(2026, 12, 16),
        clock=FakeWallClock(datetime(2026, 12, 25, 9, 0, 0, tzinfo=UTC)),
    )
    with record_change(notebook, user_id=None, campaign_id=campaign_id) as write:
        write.change(SESSION, {"id": a_week_ago, "title": "The Old Mill"})
    with read_notebook(notebook) as reading:
        position = position_text(reading.position)

    response = await notebook_client.get(f"/api/campaigns/{campaign_id}/sessions")

    assert response.status_code == 200
    assert response.json() == {
        "position": position,
        "data": [
            {
                "id": str(a_week_ago),
                "number": 40,
                "date": "2026-12-16",
                "title": "The Old Mill",
                "asks_from": None,
            },
            {
                "id": str(tonight),
                "number": 41,
                "date": "2026-12-23",
                "title": None,
                "asks_from": "2026-12-24T16:14:07.312Z",
            },
        ],
    }


async def test_a_campaign_without_a_session_gives_none(
    notebook: Database, notebook_client: httpx2.AsyncClient
) -> None:
    campaign_id = add_another_campaign(notebook)
    response = await notebook_client.get(f"/api/campaigns/{campaign_id}/sessions")
    assert response.status_code == 200
    assert response.json()["data"] == []


async def test_a_session_gets_the_number_its_campaign_said_it_would(
    notebook: Database, notebook_client: httpx2.AsyncClient
) -> None:
    campaign_id = add_another_campaign(notebook)
    anna = find_or_add_user(notebook, issuer="https://login.example.org", subject="a")
    address, follows = f"/api/campaigns/{campaign_id}", None
    for expected in (40, 41):
        campaign = (await notebook_client.get(address)).json()["data"]
        assert campaign["next_session_number"] == expected
        assert campaign in (await notebook_client.get("/api/campaigns")).json()["data"]

        start = SessionStart(campaign_id, follows, date(2026, 12, 23))
        follows = start_session(notebook, start, user_id=anna).session_id

        latest = (await notebook_client.get(f"{address}/sessions")).json()["data"][-1]
        assert (latest["id"], latest["number"]) == (str(follows), expected)
