# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The application factory."""

import os
from typing import Final

from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRoute

from rpg_tracker import __version__
from rpg_tracker.api.client_files import FALLBACK_PAGE, ClientCacheControl
from rpg_tracker.api.login import LoginSettings, add_login
from rpg_tracker.api.schemas import Health, Person, VersionInfo

_NAME = "rpg-tracker"
DOCS_PATH: Final = "/api/docs"
"""Where the API's interactive page is served."""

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


async def _docs_page(_request: Request) -> HTMLResponse:
    """The API's interactive page (Swagger UI), loading its assets from the CDN.

    It asks for the description as ``openapi.json``, relative to
    ``/api/docs``, so that behind a proxy that strips a path prefix (#262) it
    asks under that prefix. FastAPI's own page uses an absolute address,
    prefixed only with the ASGI ``root_path``, which this server does not set.

    Args:
        _request: The request; unused.

    Returns:
        The page.
    """
    return get_swagger_ui_html(openapi_url="openapi.json", title=f"{_NAME} - Swagger UI")


def create_app(login: LoginSettings) -> FastAPI:
    """Build the application.

    The API description and its interactive page are served under /api as
    well, so the client owns every path outside it. When the environment
    variable ``RPG_TRACKER_CLIENT_DIR`` names the client's build, FastAPI's
    ``app.frontend()`` answers every request no route matched from it, and
    ``ClientCacheControl`` says how long a browser may keep each answer.
    In front of everything, the login refuses every request that did not
    come from the proxy with a name, except the health answer.

    Args:
        login: The proxy's address ranges and the name header.

    Returns:
        A new application with every route registered.
    """
    app = FastAPI(
        title=_NAME,
        version=__version__,
        openapi_url="/api/openapi.json",
        # The interactive page is registered below, so it can ask for the
        # description by a relative address.
        docs_url=None,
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

    @app.get("/api/health")
    async def read_health() -> Health:
        """Say that the server is up, for the image's health check."""
        return Health(status="up")

    @app.get("/api/me")
    async def read_current_person(request: Request) -> Person:
        """Name the person asking, as the proxy named them."""
        return Person(name=request.user.display_name)

    @app.get("/api/version")
    async def read_version() -> VersionInfo:
        """Report which software is answering, and which version of it."""
        return VersionInfo(name=_NAME, version=__version__)

    app.add_route(DOCS_PATH, _docs_page, include_in_schema=False)

    client_dir = os.environ.get(CLIENT_DIR_VARIABLE)
    if client_dir:
        # Checked here, so a missing build or fallback page stops the start.
        app.frontend("/", directory=client_dir, fallback=FALLBACK_PAGE, check_dir=True)
        app.add_middleware(ClientCacheControl)

    add_login(app, login)
    return app
