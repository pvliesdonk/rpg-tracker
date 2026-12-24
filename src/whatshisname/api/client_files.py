# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The files of the client's build: serving them, and how long a browser may keep them.

FastAPI's ``frontend()`` serves the build but sets no Cache-Control.
Which header each file needs, and why, is in
``docs/design/reference/sveltekit-spa-served-by-python.md``.
"""

from typing import TYPE_CHECKING, Final

from fastapi import APIRouter, Depends, Request

# Private, and what Starlette's routing and FastAPI's frontend() match on; the
# same function keeps this check in step with them (docs/design/reference/asgi-root-path.md).
from starlette._utils import get_route_path
from starlette.datastructures import MutableHeaders
from starlette.exceptions import HTTPException
from starlette.status import HTTP_200_OK, HTTP_304_NOT_MODIFIED, HTTP_404_NOT_FOUND

if TYPE_CHECKING:
    from starlette.types import ASGIApp, Message, Receive, Scope, Send

CLIENT_DIR_VARIABLE: Final = "WHATSHISNAME_CLIENT_DIR"
"""Names the client's build to serve; unset, the server answers only /api."""

FALLBACK_PAGE: Final = "index.html"
"""The page that starts the client's router, named in ``client/vite.config.ts``."""

CACHE_FOREVER = "public, max-age=31536000, immutable"
"""For files whose name changes whenever their content does."""

REVALIDATE = "no-cache"
"""For every other file: kept, but checked with the server before each use."""

_IMMUTABLE_DIR = "_app/immutable/"
_API_PREFIX = "/api"
_PAGE_TYPE = "text/html"


def cache_control(path: str, content_type: str) -> str:
    """Choose the Cache-Control value for a file the client's build answers with.

    Args:
        path: The request's path inside the build, without a leading slash.
        content_type: The answer's Content-Type, or an empty string.

    Returns:
        ``CACHE_FOREVER`` under ``_app/immutable/``, where every name carries
        a hash of the content, when the answer names a type other than a
        page: ``app.frontend()`` answers a navigation to a missing file with
        the fallback page, which must never be kept under a chunk's name.
        ``REVALIDATE`` for anything else, the fallback page and an answer
        without a type included, so that a phone sees a new build on its next
        visit.
    """
    is_file = bool(content_type) and not content_type.lower().startswith(_PAGE_TYPE)
    if path.startswith(_IMMUTABLE_DIR) and is_file:
        return CACHE_FOREVER
    return REVALIDATE


def is_api_path(path: str) -> bool:
    """Tell whether a request path belongs to the API rather than the client.

    Args:
        path: The request's path.

    Returns:
        Whether the path is /api or under it.
    """
    return path == _API_PREFIX or path.startswith(_API_PREFIX + "/")


async def _refuse_api_path(request: Request) -> None:
    """Answer 404 for an address under /api, which ``frontend()`` would answer with the page."""
    if is_api_path(get_route_path(request.scope)):
        raise HTTPException(HTTP_404_NOT_FOUND)


def client_router(directory: str) -> APIRouter:
    """Make the router that answers from the client's build.

    It answers what no route of the application matched. Under /api that is
    always a 404, for a browser's navigation too.

    Args:
        directory: The client's build.

    Returns:
        The router, to include in the application.

    Raises:
        RuntimeError: When the build or its fallback page is missing.
    """
    router = APIRouter(dependencies=[Depends(_refuse_api_path)])
    router.frontend("/", directory=directory, fallback=FALLBACK_PAGE, check_dir=True)
    return router


class ClientCacheControl:
    """Adds Cache-Control and ``Vary: Accept`` to the answers outside /api.

    Outside /api, only the client's build answers, so every 200 there is one
    of its files or its fallback page, and gets Cache-Control chosen from
    what it is. A 304 must repeat Cache-Control too, but carries no
    Content-Type to choose by, so it gets ``REVALIDATE``: a 304 under a
    chunk's name may stand for the page. Which of a file, the page or a 404
    comes back depends on the request's Accept, so every answer there varies
    with it, errors included. Answers under /api are passed on unchanged.
    """

    def __init__(self, app: ASGIApp) -> None:
        """Wrap the application.

        Args:
            app: The application whose answers get the header.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Pass the request on, adding the headers to the answer it gets.

        Args:
            scope: The request's ASGI scope.
            receive: The ASGI receive channel.
            send: The ASGI send channel.
        """
        if scope["type"] != "http" or is_api_path(get_route_path(scope)):
            await self.app(scope, receive, send)
            return
        path = get_route_path(scope).lstrip("/")

        async def send_with_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers.add_vary_header("Accept")
                if message["status"] == HTTP_200_OK:
                    content_type = headers.get("content-type", "")
                    headers["cache-control"] = cache_control(path, content_type)
                elif message["status"] == HTTP_304_NOT_MODIFIED:
                    headers["cache-control"] = REVALIDATE
            await send(message)

        await self.app(scope, receive, send_with_header)
