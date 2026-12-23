# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the version route and of how the API answers what it does not know."""

from importlib.metadata import version
from typing import TYPE_CHECKING

import pytest

from whatshisname.api.forgery import REQUEST_HEADER
from whatshisname.api.problems import PROBLEM_MEDIA_TYPE

if TYPE_CHECKING:
    import httpx2

pytestmark = [pytest.mark.small, pytest.mark.anyio]


async def test_version_reports_name_and_installed_version(client: httpx2.AsyncClient) -> None:
    response = await client.get("/api/version")
    assert response.status_code == 200
    assert response.json() == {"name": "Whatshisname", "version": version("whatshisname")}


async def test_unknown_api_path_is_a_problem_404(client: httpx2.AsyncClient) -> None:
    response = await client.get("/api/nope")
    assert response.status_code == 404
    assert response.headers["content-type"] == PROBLEM_MEDIA_TYPE


async def test_wrong_method_is_a_problem_405(client: httpx2.AsyncClient) -> None:
    # Sent as the page would: without the header, the forged-request defence answers first.
    response = await client.post("/api/version", headers={REQUEST_HEADER: "whatshisname"})
    assert response.status_code == 405
    assert response.headers["content-type"] == PROBLEM_MEDIA_TYPE


async def test_api_description_names_the_version_route(client: httpx2.AsyncClient) -> None:
    response = await client.get("/api/openapi.json")
    assert response.status_code == 200
    assert "/api/version" in response.json()["paths"]


async def test_a_trailing_slash_is_a_problem_404_not_a_redirect(client: httpx2.AsyncClient) -> None:
    # A redirect under /api is how an expired login will look to the client,
    # so the application itself never answers with one.
    response = await client.get("/api/version/")
    assert response.status_code == 404
    assert response.headers["content-type"] == PROBLEM_MEDIA_TYPE
