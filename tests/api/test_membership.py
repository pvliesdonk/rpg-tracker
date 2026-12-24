# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the check that only a member of a campaign changes something in it.

They ask routes made for the test, on a router that has what ``campaign_router``
has. That every route that may change something has the check is in
``test_conventions.py``.
"""

from typing import TYPE_CHECKING

import httpx2
import pytest
from fastapi import APIRouter
from pydantic import BaseModel

from scripts.developer_server import DEVELOPER_ISSUER
from tests.support.campaigns import add_another_campaign, add_member
from tests.support.database import rows
from tests.support.login import AS_DEVELOPER
from whatshisname.api.app import create_app
from whatshisname.api.campaigns import campaign_router
from whatshisname.api.forgery import REQUEST_HEADER
from whatshisname.api.problems import NOT_A_MEMBER, PROBLEM_MEDIA_TYPE
from whatshisname.storage.tables import CAMPAIGN
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
    from uuid import UUID

    from whatshisname.storage.engines import Database

pytestmark = [pytest.mark.medium, pytest.mark.anyio]


class _Thing(BaseModel):
    """What the test's own write takes."""

    name: str


@pytest.fixture
async def http(notebook: Database) -> AsyncIterator[httpx2.AsyncClient]:
    """A client of an application with a read and a write of its own in a campaign."""
    app = create_app(AS_DEVELOPER, notebook)
    router = APIRouter(
        prefix="/api" + campaign_router.prefix, dependencies=campaign_router.dependencies
    )

    @router.get("/things")
    async def read_things() -> list[str]:
        return []

    @router.post("/things")
    async def add_thing(thing: _Thing) -> str:
        return thing.name

    app.include_router(router)
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(
        transport=transport, base_url="http://testserver", headers={REQUEST_HEADER: "tests"}
    ) as client:
        yield client


@pytest.fixture
def campaign_id(notebook: Database) -> UUID:
    """The identifier of the first campaign."""
    [campaign] = rows(notebook, CAMPAIGN)
    found: UUID = campaign["id"]
    return found


def alice(database: Database) -> UUID:
    """The user every request is from."""
    return find_or_add_user(database, issuer=DEVELOPER_ISSUER, subject="alice")


async def test_a_member_writes(
    notebook: Database, http: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    add_member(notebook, campaign_id, name="Alice", user_id=alice(notebook), archived=0)

    response = await http.post(f"/api/campaigns/{campaign_id}/things", json={"name": "lamp"})

    assert (response.status_code, response.json()) == (200, "lamp")


async def test_a_user_with_a_member_in_another_campaign_only_reads(
    notebook: Database, http: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    another = add_another_campaign(notebook)
    add_member(notebook, another, name="Alice", user_id=alice(notebook), archived=0)
    add_member(notebook, campaign_id, name="Anna", user_id=None, archived=0)

    refused = await http.post(f"/api/campaigns/{campaign_id}/things", json={"name": "lamp"})
    read = await http.get(f"/api/campaigns/{campaign_id}/things")

    assert refused.status_code == 403
    assert refused.headers["content-type"] == PROBLEM_MEDIA_TYPE
    assert refused.json() == {
        "type": NOT_A_MEMBER,
        "title": "Only a member of the campaign can change something in it",
        "status": 403,
    }
    assert read.status_code == 200


async def test_an_archived_member_does_not_write(
    notebook: Database, http: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    add_member(notebook, campaign_id, name="Alice", user_id=alice(notebook), archived=1)

    response = await http.post(f"/api/campaigns/{campaign_id}/things", json={"name": "lamp"})

    assert response.json()["type"] == NOT_A_MEMBER


async def test_only_a_body_that_is_no_json_is_refused_before_the_user_is(
    http: httpx2.AsyncClient, campaign_id: UUID
) -> None:
    # FastAPI reads the body before any dependency, and checks it after them.
    address = f"/api/campaigns/{campaign_id}/things"

    of_another_shape = await http.post(address, json={"title": 1})
    no_json = await http.post(address, content="{", headers={"content-type": "application/json"})

    assert (of_another_shape.status_code, no_json.status_code) == (403, 422)
