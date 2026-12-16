# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""How long a browser may keep the files of the client's build.

FastAPI's ``app.frontend()`` serves the build but sets no Cache-Control.
Which header each file needs, and why, is in
``docs/design/reference/sveltekit-spa-served-by-python.md``.
"""

from typing import TYPE_CHECKING, Final

from starlette.datastructures import Headers, MutableHeaders

if TYPE_CHECKING:
    from starlette.types import ASGIApp, Message, Receive, Scope, Send

FALLBACK_PAGE: Final = "index.html"
"""The page that starts the client's router, named in ``client/vite.config.ts``."""

CACHE_FOREVER = "public, max-age=31536000, immutable"
"""For files whose name changes whenever their content does."""

REVALIDATE = "no-cache"
"""For every other file: kept, but checked with the server before each use."""

_IMMUTABLE_DIR = "_app/immutable/"
_API_PREFIX = "/api"
_CACHEABLE_STATUSES = frozenset({200, 304})
_HTML_TYPES = frozenset({"text/html", "application/xhtml+xml"})


def cache_control(path: str, accept: str) -> str:
    """Choose the Cache-Control value for an answer from the client's build.

    Args:
        path: The request's path inside the build, without a leading slash.
        accept: The request's Accept header, or an empty string.

    Returns:
        ``CACHE_FOREVER`` under ``_app/immutable/``, where every name carries
        a hash of the content, unless the request is a navigation:
        ``app.frontend()`` answers a navigation to a missing file with the
        fallback page, which must never be kept under a chunk's name.
        ``REVALIDATE`` for anything else, the fallback page included, so
        that a phone sees a new build on its next visit.
    """
    if path.startswith(_IMMUTABLE_DIR) and not accepts_html(accept):
        return CACHE_FOREVER
    return REVALIDATE


def accepts_html(accept: str) -> bool:
    """Tell whether an Accept header names HTML, as a browser's navigation does.

    The same rule by which ``app.frontend()`` decides whether a request for a
    missing file gets the fallback page.

    Args:
        accept: The request's Accept header, or an empty string.

    Returns:
        True when the header lists ``text/html`` or ``application/xhtml+xml``
        with a quality other than zero.
    """
    for item in accept.split(","):
        media_type, _, parameters = item.partition(";")
        if media_type.strip().lower() in _HTML_TYPES and not _refused(parameters):
            return True
    return False


def _refused(parameters: str) -> bool:
    """Tell whether a media range's parameters give it a quality of zero."""
    for parameter in parameters.split(";"):
        name, _, value = parameter.partition("=")
        if name.strip().lower() == "q":
            try:
                return float(value) == 0
            except ValueError:
                return False
    return False


def _is_api_path(path: str) -> bool:
    """Tell whether a request path belongs to the API rather than the client."""
    return path == _API_PREFIX or path.startswith(_API_PREFIX + "/")


class ClientCacheControl:
    """Adds Cache-Control and ``Vary: Accept`` to the answers outside /api.

    Outside /api, only the client's build answers, so every 200 or 304 there
    is one of its files or its fallback page, and gets Cache-Control. Which
    of a file, the page or a 404 comes back depends on the request's Accept,
    so every answer there varies with it, errors included. Answers under
    /api are passed on unchanged.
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
        if scope["type"] != "http" or _is_api_path(scope["path"]):
            await self.app(scope, receive, send)
            return
        accept = Headers(scope=scope).get("accept", "")
        value = cache_control(scope["path"].lstrip("/"), accept)

        async def send_with_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers.add_vary_header("Accept")
                if message["status"] in _CACHEABLE_STATUSES:
                    headers["cache-control"] = value
            await send(message)

        await self.app(scope, receive, send_with_header)
