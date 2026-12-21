# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The application factory."""

import os
from collections.abc import Awaitable, Callable
from typing import Final

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.routing import APIRoute
from starlette.status import HTTP_204_NO_CONTENT, HTTP_404_NOT_FOUND

from whatshisname import __version__
from whatshisname.api.client_files import CLIENT_DIR_VARIABLE, FALLBACK_PAGE, ClientCacheControl
from whatshisname.api.forgery import RefuseForgedRequests
from whatshisname.api.login import API_DESCRIPTION_PATH, API_DOCS_PATH, DevLogin, add_dev_login
from whatshisname.api.oidc import OidcLogin, add_oidc_login
from whatshisname.api.schemas import Health, User, VersionInfo

_NAME = "Whatshisname"

NO_LOGOUT: Final = "This login has no logout"

__all__ = ["CLIENT_DIR_VARIABLE", "AnyLogin", "create_app"]

type AnyLogin = OidcLogin | DevLogin
"""How the server learns who is asking: its own login, or a developer's fixed name."""


def _operation_id(route: APIRoute) -> str:
    """Name an operation after its route function.

    The generated client takes its names from the operation ids, so they are
    chosen rather than FastAPI's default, which runs the function's name, the
    path and the method together. FastAPI warns when two routes share an id,
    and the tests turn that warning into a failure. How FastAPI uses the id:
    ``docs/design/reference/fastapi-openapi.md``.
    """
    return route.name


def create_app(login: AnyLogin) -> FastAPI:
    """Build the application.

    The API description and its interactive page are served under /api as
    well, so the client owns every path outside it. When the environment
    variable ``WHATSHISNAME_CLIENT_DIR`` names the client's build, FastAPI's
    ``app.frontend()`` answers every request no route matched from it, and
    ``ClientCacheControl`` says how long a browser may keep each answer.
    In front of everything, the notebook's own ``OidcLogin`` refuses every
    request without a login session, except the health answer, the API
    description and its page, the tab's icon and an iPhone's home-screen
    icon (``OPEN_PATHS``), and sends a browser's navigation to log in;
    a developer's ``DevLogin`` names every request instead.
    Inside the login, ``RefuseForgedRequests`` refuses a request that may
    change something unless the notebook's page sent it. ``/api/logout``
    ends the login session under the notebook's own login, and answers 404 under
    a developer's fixed name.

    Args:
        login: The notebook's own login, or a developer's fixed name.

    Returns:
        A new application with every route registered.
    """
    app = FastAPI(
        title=_NAME,
        version=__version__,
        openapi_url=API_DESCRIPTION_PATH,
        docs_url=API_DOCS_PATH,
        redoc_url=None,
        # FastAPI would otherwise register this helper page at /docs/…,
        # outside /api; nothing here signs in through the interactive page.
        swagger_ui_oauth2_redirect_url=None,
        # A path that differs only by a trailing slash is unknown, not
        # redirected: a client's call under /api never meets a redirect,
        # so that an ended login stays a plain 401 to it.
        redirect_slashes=False,
        generate_unique_id_function=_operation_id,
    )

    @app.get("/api/health")
    async def read_health() -> Health:
        """Say that the server is up, for the image's health check."""
        return Health(status="up")

    @app.get("/api/me")
    async def read_current_user(request: Request) -> User:
        """Name the user asking, as the login named them."""
        return User(name=request.user.display_name)

    @app.get("/api/version")
    async def read_version() -> VersionInfo:
        """Report which software is answering, and which version of it."""
        return VersionInfo(name=_NAME, version=__version__)

    client_dir = os.environ.get(CLIENT_DIR_VARIABLE)
    if client_dir:
        # Checked here, so a missing build or fallback page stops the start.
        app.frontend("/", directory=client_dir, fallback=FALLBACK_PAGE, check_dir=True)
        app.add_middleware(ClientCacheControl)

    # Inside the login, so a request without one is still refused for that.
    app.add_middleware(RefuseForgedRequests)
    end_login_session: Callable[[Request], Awaitable[Response]] = _no_log_out
    if isinstance(login, OidcLogin):
        end_login_session = add_oidc_login(app, login)
    else:
        add_dev_login(app, login)

    @app.post(
        "/api/logout",
        status_code=HTTP_204_NO_CONTENT,
        responses={HTTP_404_NOT_FOUND: {"description": "This login has no logout"}},
    )
    async def log_out(request: Request) -> Response:
        """Log the user out: end their login session in the notebook.

        The login service's own session stays. Only the notebook's own login
        has a login session to end; under a developer's fixed name the answer is 404.
        """
        return await end_login_session(request)

    return app


async def _no_log_out(_request: Request) -> Response:
    """Logging out under a developer's fixed name: not possible."""
    return JSONResponse({"detail": NO_LOGOUT}, status_code=HTTP_404_NOT_FOUND)
