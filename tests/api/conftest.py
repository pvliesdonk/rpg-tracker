# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Fixtures for tests that call the application in-process."""

from typing import TYPE_CHECKING

import httpx2
import pytest

from rpg_tracker.api.app import create_app

if TYPE_CHECKING:
    from collections.abc import AsyncIterator


@pytest.fixture
def anyio_backend() -> str:
    """Run async tests on asyncio only."""
    return "asyncio"


@pytest.fixture
async def client() -> AsyncIterator[httpx2.AsyncClient]:
    """A client that calls the application directly, with no thread and no socket.

    Starlette's TestClient starts a thread, which the small-test guard
    refuses; this transport keeps API tests small.
    """
    transport = httpx2.ASGITransport(app=create_app())
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        yield http
