# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login tests build the application with when the login is not what they test."""

from typing import TYPE_CHECKING, Final

from starlette.authentication import AuthCredentials, AuthenticationBackend, SimpleUser
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse, Response

from scripts.developer_server import FixedNameLogin
from tests.fakes.oidc_provider import CLIENT_ID, CLIENT_SECRET, ISSUER
from whatshisname.api.login import OPEN_PATHS, RequireLogin
from whatshisname.api.oidc import OidcLogin

if TYPE_CHECKING:
    from fastapi import FastAPI
    from starlette.requests import HTTPConnection, Request

    from whatshisname.api.login import EndLoginSession

AS_DEVELOPER: Final = FixedNameLogin(name="alice")
"""Every request is from alice, as in a developer's run."""

NOTEBOOK_URL: Final = "https://notebook.example.org"
"""Where the notebook of ``WITHOUT_A_LOGIN_SESSION`` is reached."""

WITHOUT_A_LOGIN_SESSION: Final = OidcLogin(
    issuer=ISSUER, client_id=CLIENT_ID, client_secret=CLIENT_SECRET, public_url=NOTEBOOK_URL
)
"""The notebook's own login, for requests that carry no login session.

Nothing reaches the login service until someone logs in, so a test that
logs nobody in needs no fake of it.
"""


class HeaderLogin(AuthenticationBackend):
    """A login the package does not have: a request says who is asking in ``X-Test-User``.

    It stands for any login made outside the package, so it uses only what
    the package offers one. Logging out answers whom it logged out.
    """

    async def authenticate(self, conn: HTTPConnection) -> tuple[AuthCredentials, SimpleUser] | None:
        """Name the user in the header, or nobody without it."""
        name = conn.headers.get("x-test-user")
        return (AuthCredentials(["authenticated"]), SimpleUser(name)) if name else None

    def put_in_front_of(self, app: FastAPI) -> EndLoginSession:
        """Refuse a request without the header, and answer a logout."""
        app.add_middleware(RequireLogin, open_paths=OPEN_PATHS)
        app.add_middleware(AuthenticationMiddleware, backend=self)
        return self._end_login_session

    async def _end_login_session(self, request: Request) -> Response:
        """Say whose login session would have ended."""
        return JSONResponse({"logged out": request.user.display_name})
