# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of refusing a query parameter the description does not name.

That every route of the notebook does it is in ``test_route_errors.py``; that
the client's files and the login's steps do not, in ``test_client_files.py``
and ``test_oidc_login.py``.
"""

from typing import TYPE_CHECKING, Annotated, Any

import httpx2
import pytest
from fastapi import APIRouter, Depends, FastAPI, Query

from whatshisname.api.parameters import RefuseUnknownParameters
from whatshisname.api.problems import INVALID_REQUEST, answer_errors_as_problems

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

pytestmark = [pytest.mark.small, pytest.mark.anyio]


async def _limit(limit: int = 10) -> int:
    """A dependency of a router, with a parameter of its own."""
    return limit


@pytest.fixture
async def http() -> AsyncIterator[httpx2.AsyncClient]:
    """A client of an application whose one route takes ``after``, and ``limit`` from a router."""
    # The function's name, as the notebook's application has it.
    app = FastAPI(generate_unique_id_function=lambda route: route.name)
    answer_errors_as_problems(app)
    inner = APIRouter()

    @inner.get("/changes")
    async def read_changes(first: Annotated[str, Query(alias="after")] = "") -> str:
        return first

    @inner.get("/hidden", include_in_schema=False)
    async def read_hidden(after: str = "") -> str:
        return after

    outer = APIRouter(prefix="/api", dependencies=[Depends(RefuseUnknownParameters())])
    outer.include_router(inner, dependencies=[Depends(_limit)])
    app.include_router(outer)
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


async def test_the_parameters_of_a_route_and_of_a_router_around_it_are_known(
    http: httpx2.AsyncClient,
) -> None:
    response = await http.get("/api/changes?after=x&limit=3")
    assert response.status_code == 200
    assert response.json() == "x"


@pytest.mark.parametrize(
    ("query", "names"),
    [
        ("aftr=hunter2", ["aftr"]),
        # The name in the code is not the one the description gives.
        ("first=hunter2&after=x&more", ["first", "more"]),
    ],
    ids=["misspelt", "two-beside-a-known-one"],
)
async def test_each_unknown_parameter_is_named_and_its_value_is_not(
    http: httpx2.AsyncClient, query: str, names: list[str]
) -> None:
    response = await http.get(f"/api/changes?{query}")
    mistakes: list[dict[str, Any]] = [
        {"place": ["query", name], "kind": "extra_forbidden"} for name in names
    ]
    assert response.status_code == 422
    assert response.json()["type"] == INVALID_REQUEST
    assert response.json()["errors"] == mistakes
    assert "hunter2" not in response.text


async def test_a_route_outside_the_description_takes_none(http: httpx2.AsyncClient) -> None:
    assert (await http.get("/api/hidden?after=x")).status_code == 422
