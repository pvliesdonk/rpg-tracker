# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the route that names the person asking.

Its refusal without a login is the login layer's, tested in test_login.py.
"""

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    import httpx2

pytestmark = [pytest.mark.small, pytest.mark.anyio]


async def test_the_api_names_the_person_asking(client: httpx2.AsyncClient) -> None:
    response = await client.get("/api/me")
    assert response.status_code == 200
    assert response.json() == {"name": "alice"}
