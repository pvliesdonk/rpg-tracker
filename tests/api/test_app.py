# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of how the application is put together."""

import pytest
from starlette.routing import Route

from rpg_tracker.api.app import create_app


@pytest.mark.small
def test_every_route_is_under_the_api_prefix() -> None:
    # Everything outside /api belongs to the client.
    paths = [route.path for route in create_app().routes if isinstance(route, Route)]
    assert paths
    assert [path for path in paths if not path.startswith("/api/")] == []
