# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The defence against a request another site makes a logged-in browser send.

A request that changes something must carry the notebook's own header, which
a page on another origin cannot add without the server's CORS consent, and
the server gives none; the browser's ``Sec-Fetch-Site``, when it sends one,
must say the request came from the notebook's own origin. How it behaves:
``docs/design/login.md``, Forged requests; why: RFC 10017 §6.1.3.3.2 and
OWASP's CSRF sheet, in ``docs/design/reference/browser-app-oauth-practice.md``.
"""

from typing import TYPE_CHECKING, Final

# Private, and what Starlette's routing matches on; the same function keeps
# this check in step with it (docs/design/reference/asgi-root-path.md).
from starlette._utils import get_route_path
from starlette.datastructures import Headers
from starlette.responses import PlainTextResponse, Response
from starlette.status import HTTP_403_FORBIDDEN

from whatshisname.api.client_files import is_api_path
from whatshisname.api.problems import FORGED_REQUEST, problem_response
from whatshisname.api.schemas import ForgedRequest

if TYPE_CHECKING:
    from starlette.types import ASGIApp, Receive, Scope, Send

REQUEST_HEADER: Final = "X-Requested-With"
"""The header the notebook's page sends on every call; its value is not checked."""

SAFE_METHODS: Final = frozenset({"GET", "HEAD", "OPTIONS", "TRACE"})
"""RFC 9110 §9.2.1's safe methods: every other method may change something."""

_REFUSED: Final = "Not sent by the notebook's page"

_NO_STORE: Final = {"cache-control": "no-store"}


class RefuseForgedRequests:
    """Refuses a request that may change something unless the notebook's page sent it.

    A request with an unsafe method is refused with 403 when it lacks
    ``REQUEST_HEADER`` (or carries it empty), or when its ``Sec-Fetch-Site``
    is present and is not ``same-origin``: the owner's other services on
    sibling hosts count as foreign. Safe methods, WebSockets and lifespan
    events pass.
    """

    def __init__(self, app: ASGIApp) -> None:
        """Wrap the application.

        Args:
            app: The application behind the defence.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Pass the request on, or refuse it as forged.

        Args:
            scope: The request's ASGI scope.
            receive: The ASGI receive channel.
            send: The ASGI send channel.
        """
        if scope["type"] != "http" or scope["method"] in SAFE_METHODS or _from_page(scope):
            await self.app(scope, receive, send)
            return
        await _refusal(get_route_path(scope))(scope, receive, send)


def _from_page(scope: Scope) -> bool:
    """Tell whether a request carries the page's header and no foreign origin."""
    headers = Headers(scope=scope)
    site = headers.get("sec-fetch-site")
    return bool(headers.get(REQUEST_HEADER)) and site in {None, "same-origin"}


def _refusal(path: str) -> Response:
    """The answer to a forged request: a problem under /api, plain text elsewhere."""
    status = HTTP_403_FORBIDDEN
    if is_api_path(path):
        return problem_response(ForgedRequest(type=FORGED_REQUEST, title=_REFUSED, status=status))
    return PlainTextResponse(_REFUSED, status_code=status, headers=_NO_STORE)
