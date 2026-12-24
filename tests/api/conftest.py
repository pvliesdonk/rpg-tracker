# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Fixtures for tests that call the application in-process."""

from typing import TYPE_CHECKING

import httpx2
import pytest

from tests.fakes.clock import FakeClock, FakeWallClock
from tests.fakes.oidc_provider import FakeOidcProvider
from tests.support.login import AS_DEVELOPER
from whatshisname.api.app import CLIENT_DIR_VARIABLE, create_app

if TYPE_CHECKING:
    from collections.abc import AsyncIterator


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
