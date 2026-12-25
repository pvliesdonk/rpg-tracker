# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login tests build the application with when the login is not what they test."""

from typing import TYPE_CHECKING, Final
from uuid import uuid7

from starlette.authentication import AuthCredentials, AuthenticationBackend
from starlette.concurrency import run_in_threadpool
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse, Response

from scripts.developer_server import FixedNameLogin
from tests.fakes.oidc_provider import CLIENT_ID, CLIENT_SECRET, ISSUER
from whatshisname.api.login import OPEN_PATHS, RequireLogin
from whatshisname.api.login_sessions import LoggedInUser
from whatshisname.api.oidc import OidcLogin
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from fastapi import FastAPI
    from starlette.requests import HTTPConnection, Request

    from whatshisname.api.login import EndLoginSession
    from whatshisname.storage.engines import Database

AS_DEVELOPER: Final = FixedNameLogin(name="alice")
"""Every request is from alice, as in a developer's run."""

HEADER_ISSUER: Final = "https://header.example.org"
"""The login service of ``HeaderLogin``'s users."""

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
    the package offers one. Logging out answers whom it logged out. It records
    each user, with their name as the subject, when the application has a
    database.
    """

    def __init__(self, database: Database | None = None) -> None:
        """Keep where the users are recorded."""
        self.database = database

    async def authenticate(
        self, conn: HTTPConnection
    ) -> tuple[AuthCredentials, LoggedInUser] | None:
        """Name the user in the header, or nobody without it."""
        name = conn.headers.get("x-test-user")
        if not name:
            return None
        user_id = (
            await run_in_threadpool(
                find_or_add_user, self.database, issuer=HEADER_ISSUER, subject=name
            )
            if self.database
            else uuid7()
        )
        return AuthCredentials(["authenticated"]), LoggedInUser(user_id=user_id, name=name)

    def put_in_front_of(self, app: FastAPI, database: Database | None) -> EndLoginSession:
        """Refuse a request without the header, and answer a logout."""
        app.add_middleware(RequireLogin, open_paths=OPEN_PATHS)
        app.add_middleware(AuthenticationMiddleware, backend=HeaderLogin(database))
        return self._end_login_session

    async def _end_login_session(self, request: Request) -> Response:
        """Say whose login session would have ended."""
        return JSONResponse({"logged out": request.user.display_name})
