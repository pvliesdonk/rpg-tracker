# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Fixtures for tests that call the application in-process."""

from typing import TYPE_CHECKING

import httpx2
import pytest

from scripts.developer_server import DEVELOPER_ISSUER
from tests.fakes.clock import FakeClock, FakeWallClock
from tests.fakes.oidc_provider import FakeOidcProvider
from tests.support.campaigns import add_member
from tests.support.database import rows
from tests.support.login import AS_DEVELOPER
from whatshisname.api.app import CLIENT_DIR_VARIABLE, create_app
from whatshisname.api.forgery import REQUEST_HEADER
from whatshisname.storage.campaigns import make_first_campaign
from whatshisname.storage.tables import CAMPAIGN
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
    from uuid import UUID

    from whatshisname.storage.engines import Database


@pytest.fixture
def anyio_backend() -> str:
    """Run async tests on asyncio only."""
    return "asyncio"


@pytest.fixture
async def client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[httpx2.AsyncClient]:
    """A client that calls the application directly, with no thread and no socket.

    Starlette's TestClient starts a thread, which the small-test guard
    refuses; this transport keeps API tests small. The application serves
    no client build, whatever the environment running the tests names, and
    every request is from alice, as in a developer's run.
    """
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    transport = httpx2.ASGITransport(app=create_app(AS_DEVELOPER))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        yield http


@pytest.fixture
def notebook(database: Database) -> Database:
    """A database with the first campaign, The Salt Road, in it."""
    make_first_campaign(database, "The Salt Road")
    return database


@pytest.fixture
def campaign_id(notebook: Database) -> UUID:
    """The identifier of the first campaign."""
    [campaign] = rows(notebook, CAMPAIGN)
    found: UUID = campaign["id"]
    return found


@pytest.fixture
async def notebook_client(
    notebook: Database, monkeypatch: pytest.MonkeyPatch
) -> AsyncIterator[httpx2.AsyncClient]:
    """As ``client``, of an application that has ``notebook``, which makes a test medium."""
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    transport = httpx2.ASGITransport(app=create_app(AS_DEVELOPER, notebook))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        yield http


@pytest.fixture
def writer(
    notebook: Database, notebook_client: httpx2.AsyncClient, campaign_id: UUID
) -> httpx2.AsyncClient:
    """A client whose user, alice, has a member in the campaign, asking as the page does."""
    alice = find_or_add_user(notebook, issuer=DEVELOPER_ISSUER, subject="alice")
    add_member(notebook, campaign_id, name="Alice", user_id=alice, archived=0)
    notebook_client.headers[REQUEST_HEADER] = "tests"
    return notebook_client


@pytest.fixture
def provider() -> FakeOidcProvider:
    """The login service, with Alice logged in there."""
    return FakeOidcProvider()


@pytest.fixture
def clock() -> FakeClock:
    """The clock the login's loop guard reads."""
    return FakeClock()


@pytest.fixture
def login_session_clock() -> FakeWallClock:
    """The clock the login sessions' timeouts are on."""
    return FakeWallClock()
