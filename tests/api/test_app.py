# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of how the application is put together."""

import pytest
from starlette.routing import Route

from tests.support.login import AS_DEVELOPER
from whatshisname.api.app import create_app
from whatshisname.api.problems import PROBLEM_MEDIA_TYPE


@pytest.mark.small
def test_every_route_is_under_the_api_prefix() -> None:
    # Everything outside /api belongs to the client.
    paths = [route.path for route in create_app(AS_DEVELOPER).routes if isinstance(route, Route)]
    assert paths
    assert [path for path in paths if not path.startswith("/api/")] == []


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


@pytest.mark.small
def test_every_operation_describes_its_other_errors_as_a_problem() -> None:
    paths = create_app(AS_DEVELOPER).openapi()["paths"]
    answers = [operation["responses"] for path in paths.values() for operation in path.values()]
    assert answers
    assert all(PROBLEM_MEDIA_TYPE in responses["default"]["content"] for responses in answers)
