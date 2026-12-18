# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Fixtures for tests that call the application in-process."""

from typing import TYPE_CHECKING

import httpx2
import pytest

from rpg_tracker.api.app import CLIENT_DIR_VARIABLE, create_app
from tests.support.login import AS_LOCAL_PROXY, LOGGED_IN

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
    each request arrives as the proxy would pass it on, for alice.
    """
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    transport = httpx2.ASGITransport(app=create_app(AS_LOCAL_PROXY))
    async with httpx2.AsyncClient(
        transport=transport, base_url="http://testserver", headers=LOGGED_IN
    ) as http:
        yield http
