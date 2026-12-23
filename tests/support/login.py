# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login tests build the application with when the login is not what they test."""

from typing import TYPE_CHECKING, Final
from uuid import uuid7

from starlette.authentication import AuthCredentials, AuthenticationBackend
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse, Response

from scripts.developer_server import FixedNameLogin
from tests.fakes.oidc_provider import CLIENT_ID, CLIENT_SECRET, ISSUER
from whatshisname.api.login import OPEN_PATHS, RequireLogin
from whatshisname.api.login_sessions import LoggedInUser
from whatshisname.api.oidc import OidcLogin

if TYPE_CHECKING:
    from fastapi import FastAPI
    from starlette.requests import HTTPConnection, Request

    from whatshisname.api.login import EndLoginSession
    from whatshisname.storage.engines import Database

AS_DEVELOPER: Final = FixedNameLogin(name="alice")
"""Every request is from alice, as in a developer's run."""

NOTEBOOK_URL: Final = "https://notebook.example.org"
"""Where the notebook of ``WITHOUT_A_LOGIN_SESSION`` is reached."""

USER_ID_PATH: Final = "/api/user-id"
"""Where ``tell_user_ids`` has an application answer; the API has no such route."""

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
    the package offers one. Logging out answers whom it logged out. It records
    nobody, so its users have an identifier that names no user.
    """

    async def authenticate(
        self, conn: HTTPConnection
    ) -> tuple[AuthCredentials, LoggedInUser] | None:
        """Name the user in the header, or nobody without it."""
        name = conn.headers.get("x-test-user")
        if not name:
            return None
        return AuthCredentials(["authenticated"]), LoggedInUser(user_id=uuid7(), name=name)

    def put_in_front_of(
        self,
        app: FastAPI,
        database: Database | None,  # noqa: ARG002 -- the application passes it; this login records nobody
    ) -> EndLoginSession:
        """Refuse a request without the header, and answer a logout."""
        app.add_middleware(RequireLogin, open_paths=OPEN_PATHS)
        app.add_middleware(AuthenticationMiddleware, backend=self)
        return self._end_login_session

    async def _end_login_session(self, request: Request) -> Response:
        """Say whose login session would have ended."""
        return JSONResponse({"logged out": request.user.display_name})


def tell_user_ids(app: FastAPI) -> None:
    """Have an application answer, at ``USER_ID_PATH``, which user a request is from."""

    async def read_user_id(request: Request) -> Response:
        return JSONResponse(str(request.user.user_id))

    app.add_route(USER_ID_PATH, read_user_id)
