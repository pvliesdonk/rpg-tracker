# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the API's interactive page and description under a root path."""

import httpx2
import pytest

from rpg_tracker.api.app import CLIENT_DIR_VARIABLE, create_app
from tests.support.login import AS_LOCAL_PROXY, LOGGED_IN

pytestmark = [pytest.mark.small, pytest.mark.anyio]


async def test_under_a_root_path_the_docs_and_the_description_name_the_prefix(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Behind a proxy that strips /tracker, the page must ask for the
    # description under it, and other clients find the API through
    # `servers` (docs/design/reference/asgi-root-path.md). The path carries
    # the prefix, as uvicorn passes it on.
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    transport = httpx2.ASGITransport(app=create_app(AS_LOCAL_PROXY), root_path="/tracker")
    async with httpx2.AsyncClient(
        transport=transport, base_url="http://testserver", headers=LOGGED_IN
    ) as http:
        page = await http.get("/tracker/api/docs")
        description = await http.get("/tracker/api/openapi.json")
    assert "url: '/tracker/api/openapi.json'" in page.text
    assert description.json()["servers"] == [{"url": "/tracker"}]
