# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The application factory."""

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.routing import APIRoute

from rpg_tracker import __version__
from rpg_tracker.api.client_files import ClientFiles
from rpg_tracker.api.schemas import VersionInfo

_NAME = "rpg-tracker"

CLIENT_DIR_VARIABLE = "RPG_TRACKER_CLIENT_DIR"
"""Names the client's build to serve; unset, the server answers only /api."""


def _operation_id(route: APIRoute) -> str:
    """Name an operation after its route function.

    The generated client takes its names from the operation ids, so they are
    chosen rather than FastAPI's default, which runs the function's name, the
    path and the method together. FastAPI warns when two routes share an id,
    and the tests turn that warning into a failure.
    """
    return route.name


def create_app() -> FastAPI:
    """Build the application.

    The API description and its interactive page are served under /api as
    well, so the client owns every path outside it. When the environment
    variable ``RPG_TRACKER_CLIENT_DIR`` names the client's build, every
    request no route matched is answered from it (``ClientFiles``).

    Returns:
        A new application with every route registered.
    """
    app = FastAPI(
        title=_NAME,
        version=__version__,
        openapi_url="/api/openapi.json",
        docs_url="/api/docs",
        redoc_url=None,
        # FastAPI would otherwise register this helper page at /docs/…,
        # outside /api; nothing here signs in through the interactive page.
        swagger_ui_oauth2_redirect_url=None,
        # A path that differs only by a trailing slash is unknown, not
        # redirected: a redirect under /api is how an expired login will
        # look to the client.
        redirect_slashes=False,
        generate_unique_id_function=_operation_id,
    )

    @app.get("/api/version")
    async def read_version() -> VersionInfo:
        """Report which software is answering, and which version of it."""
        return VersionInfo(name=_NAME, version=__version__)

    client_dir = os.environ.get(CLIENT_DIR_VARIABLE)
    if client_dir:
        app.router.default = ClientFiles(Path(client_dir), not_found=app.router.default)

    return app
