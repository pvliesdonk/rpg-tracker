# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The client's build, served from the server's own origin.

How a SvelteKit single-page build expects to be served, and why this is not
FastAPI's ``app.frontend()``, is in
``docs/design/reference/sveltekit-spa-served-by-python.md``.
"""

from typing import TYPE_CHECKING

from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.staticfiles import StaticFiles
from starlette.status import HTTP_404_NOT_FOUND

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.responses import Response
    from starlette.types import ASGIApp, Receive, Scope, Send

FALLBACK_PAGE = "200.html"
"""The page that starts the client's router, named in ``client/vite.config.ts``."""

CACHE_FOREVER = "public, max-age=31536000, immutable"
"""For files whose name changes whenever their content does."""

REVALIDATE = "no-cache"
"""For every other file: kept, but checked with the server before each use."""

_IMMUTABLE_DIR = "_app/immutable/"
_API_PREFIX = "/api"
_HTML_TYPES = frozenset({"text/html", "application/xhtml+xml"})


def cache_control(path: str) -> str:
    """Choose the Cache-Control value for a file of the build.

    Args:
        path: The file's path inside the build, without a leading slash.

    Returns:
        ``CACHE_FOREVER`` under ``_app/immutable/``, where every name carries
        a hash of the content, and ``REVALIDATE`` for anything else, so that
        a phone sees a new build on its next visit.
    """
    return CACHE_FOREVER if path.startswith(_IMMUTABLE_DIR) else REVALIDATE


def accepts_html(accept: str) -> bool:
    """Tell whether an Accept header names HTML, as a browser's navigation does.

    A script, a stylesheet or ``fetch()`` sends ``*/*`` or a type of its own,
    so a file missing from the build answers them 404 rather than a page.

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


class ClientFiles(StaticFiles):
    """Answers every request that no route matched from the client's build.

    Installed as the router's default, it sees only requests that matched no
    route at all, so a wrong method on an API route still gets the router's
    405. A path under /api goes to ``not_found`` and is never the page.
    """

    def __init__(self, directory: Path, not_found: ASGIApp) -> None:
        """Check the build and keep what answers an unknown API path.

        Args:
            directory: The client's build: ``client/build`` after
                ``npm run build``.
            not_found: What answers a path under /api that no route matched:
                the router's own default.

        Raises:
            RuntimeError: The directory, or the fallback page in it, is
                missing, so the server would start without its page.
        """
        super().__init__(directory=directory)
        if not (directory / FALLBACK_PAGE).is_file():
            message = f"The client's build in {directory} has no {FALLBACK_PAGE}"
            raise RuntimeError(message)
        self._not_found = not_found

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Send a path under /api to ``not_found``, and serve any other from the build.

        Args:
            scope: The request's ASGI scope.
            receive: The ASGI receive channel.
            send: The ASGI send channel.
        """
        if scope["type"] == "http" and _is_api_path(scope["path"]):
            await self._not_found(scope, receive, send)
            return
        await super().__call__(scope, receive, send)

    async def get_response(self, path: str, scope: Scope) -> Response:
        """Answer with the file at ``path``, or with the fallback page for a navigation.

        Args:
            path: The requested path inside the build.
            scope: The request's ASGI scope.

        Returns:
            The file, or the fallback page with status 200 when the file is
            missing and the request accepts HTML, with its Cache-Control.

        Raises:
            HTTPException: 404 for a missing file the request does not take
                as a page, 405 for a method other than GET or HEAD.
        """
        try:
            response = await super().get_response(path, scope)
        except HTTPException as error:
            accept = Headers(scope=scope).get("accept", "")
            if error.status_code != HTTP_404_NOT_FOUND or not accepts_html(accept):
                raise
            path = FALLBACK_PAGE
            response = await super().get_response(path, scope)
        response.headers["cache-control"] = cache_control(path)
        return response
