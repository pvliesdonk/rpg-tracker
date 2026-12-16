# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""How long a browser may keep the files of the client's build.

FastAPI's ``app.frontend()`` serves the build but sets no Cache-Control.
Which header each file needs, and why, is in
``docs/design/reference/sveltekit-spa-served-by-python.md``.
"""

from typing import TYPE_CHECKING, Final

from starlette.datastructures import MutableHeaders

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


def cache_control(path: str) -> str:
    """Choose the Cache-Control value for a file of the build.

    Args:
        path: The request's path inside the build, without a leading slash.

    Returns:
        ``CACHE_FOREVER`` under ``_app/immutable/``, where every name carries
        a hash of the content, and ``REVALIDATE`` for anything else, the
        fallback page included, so that a phone sees a new build on its
        next visit.
    """
    return CACHE_FOREVER if path.startswith(_IMMUTABLE_DIR) else REVALIDATE


def _is_api_path(path: str) -> bool:
    """Tell whether a request path belongs to the API rather than the client."""
    return path == _API_PREFIX or path.startswith(_API_PREFIX + "/")


class ClientCacheControl:
    """Adds Cache-Control to every successful answer outside /api.

    Outside /api, only the client's build answers, so every 200 or 304 there
    is one of its files or its fallback page. Answers under /api and errors
    are passed on unchanged.
    """

    def __init__(self, app: ASGIApp) -> None:
        """Wrap the application.

        Args:
            app: The application whose answers get the header.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Pass the request on, adding Cache-Control to the answer it gets.

        Args:
            scope: The request's ASGI scope.
            receive: The ASGI receive channel.
            send: The ASGI send channel.
        """
        if scope["type"] != "http" or _is_api_path(scope["path"]):
            await self.app(scope, receive, send)
            return
        value = cache_control(scope["path"].lstrip("/"))

        async def send_with_header(message: Message) -> None:
            if message["type"] == "http.response.start" and (
                message["status"] in _CACHEABLE_STATUSES
            ):
                MutableHeaders(scope=message)["cache-control"] = value
            await send(message)

        await self.app(scope, receive, send_with_header)
