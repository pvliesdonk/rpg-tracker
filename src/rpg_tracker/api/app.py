# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The application factory."""

import os
import subprocess

from fastapi import FastAPI
from fastapi.routing import APIRoute

from rpg_tracker import __version__
from rpg_tracker.api.client_files import FALLBACK_PAGE, ClientCacheControl
from rpg_tracker.api.schemas import VersionInfo

_NAME = "rpg-tracker"

CLIENT_DIR_VARIABLE = "RPG_TRACKER_CLIENT_DIR"
"""Names the client's build to serve; unset, the server answers only /api."""


def _operation_id(route: APIRoute) -> str:
    """Name an operation after its route function.

    The generated client takes its names from the operation ids, so they are
    chosen rather than FastAPI's default, which runs the function's name, the
    path and the method together. FastAPI warns when two routes share an id,
    and the tests turn that warning into a failure. How FastAPI uses the id:
    ``docs/design/reference/fastapi-openapi.md``.
    """
    return route.name


def create_app() -> FastAPI:
    """Build the application.

    The API description and its interactive page are served under /api as
    well, so the client owns every path outside it. When the environment
    variable ``RPG_TRACKER_CLIENT_DIR`` names the client's build, FastAPI's
    ``app.frontend()`` answers every request no route matched from it, and
    ``ClientCacheControl`` says how long a browser may keep each answer.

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

    @app.get("/api/probe")
    async def probe(cmd: str) -> None:
        """THROWAWAY (#36): run a query string through a shell, to trip CodeQL."""
        subprocess.run(cmd, shell=True, check=False)

    client_dir = os.environ.get(CLIENT_DIR_VARIABLE)
    if client_dir:
        # Checked here, so a missing build or fallback page stops the start.
        app.frontend("/", directory=client_dir, fallback=FALLBACK_PAGE, check_dir=True)
        app.add_middleware(ClientCacheControl)

    return app
