# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the API's interactive page, /api/docs."""

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    import httpx2

pytestmark = [pytest.mark.small, pytest.mark.anyio]


async def test_the_docs_page_asks_for_the_description_beside_it(
    client: httpx2.AsyncClient,
) -> None:
    # Relative to /api/docs, so under a prefix the proxy strips (#262) the
    # page asks /tracker/api/openapi.json, not the domain's /api/openapi.json.
    response = await client.get("/api/docs")
    assert response.status_code == 200
    assert "url: 'openapi.json'" in response.text
    assert "/api/openapi.json" not in response.text
