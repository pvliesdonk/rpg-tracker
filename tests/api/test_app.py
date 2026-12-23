# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of how the application is put together."""

from typing import TYPE_CHECKING

import pytest
from fastapi import APIRouter
from fastapi.routing import iter_route_contexts

from tests.support.login import AS_DEVELOPER, WITHOUT_A_LOGIN_SESSION
from whatshisname.api.app import create_app

if TYPE_CHECKING:
    from fastapi import FastAPI

    from whatshisname.api.login import Login


def _paths_outside_the_api(app: FastAPI) -> list[str | None]:
    """The paths of the routes outside /api, those of an included router too."""
    paths = [route.path for route in iter_route_contexts(app.routes)]
    assert "/api/version" in paths
    return [path for path in paths if path is None or not path.startswith("/api/")]


@pytest.mark.small
@pytest.mark.parametrize(
    "login", [AS_DEVELOPER, WITHOUT_A_LOGIN_SESSION], ids=["developer", "the-notebooks-own"]
)
def test_every_route_is_under_the_api_prefix(login: Login) -> None:
    # Everything outside /api belongs to the client.
    assert _paths_outside_the_api(create_app(login)) == []


@pytest.mark.small
def test_the_prefix_check_sees_the_routes_of_an_included_router() -> None:
    app = create_app(AS_DEVELOPER)
    router = APIRouter()

    @router.get("/elsewhere")
    async def read_elsewhere() -> None: ...

    app.include_router(router)
    assert _paths_outside_the_api(app) == ["/elsewhere"]


@pytest.mark.small
def test_an_operation_id_is_the_name_of_its_route_function() -> None:
    # The generated client names its operations after these ids, so they are
    # chosen, not FastAPI's default of name, path and method run together.
    operation = create_app(AS_DEVELOPER).openapi()["paths"]["/api/version"]["get"]
    assert operation["operationId"] == "read_version"


@pytest.mark.small
def test_two_routes_with_one_function_name_are_warned_about() -> None:
    app = create_app(AS_DEVELOPER)

    @app.get("/api/other")
    async def read_version() -> None:
        """Share a name with the version route."""

    with pytest.warns(UserWarning, match="Duplicate Operation ID read_version"):
        app.openapi()
