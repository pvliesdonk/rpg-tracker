# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The notebook's own login sessions, as a request carries them.

A login session is an id in a cookie and a row in the database
(``whatshisname.storage.login_sessions``). This module has the cookie and
names the user a request is from.
How the parts behave: ``docs/design/login.md``, Login sessions.
"""

from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Final

from starlette.authentication import AuthCredentials, AuthenticationBackend, BaseUser
from starlette.concurrency import run_in_threadpool

if TYPE_CHECKING:
    from uuid import UUID

    from starlette.requests import HTTPConnection
    from starlette.responses import Response

    from whatshisname.storage.login_sessions import LoginSessions

LOGIN_SESSION_COOKIE: Final = "__Host-whatshisname-session"
"""The login session cookie's name.

``__Host-`` makes a browser insist on Secure, Path=/ and no Domain.
"""

DEFAULT_IDLE: Final = timedelta(days=7)
"""How long a login session lasts without a request, unless the operator says otherwise."""

DEFAULT_ABSOLUTE: Final = timedelta(days=30)
"""How long a login session lasts after its login, used or not, by default."""


@dataclass(frozen=True)
class LoginSessionTimeouts:
    """When a login session ends.

    Attributes:
        idle: Time without a request after which a login session ends.
        absolute: Time after the login after which a login session ends, used or not.
    """

    idle: timedelta = DEFAULT_IDLE
    absolute: timedelta = DEFAULT_ABSOLUTE


@dataclass(frozen=True)
class LoggedInUser(BaseUser):
    """The user a login session belongs to, as Starlette's ``request.user``.

    Attributes:
        user_id: The user's identifier in the database.
        name: The name the login service gave them at this login.
    """

    user_id: UUID
    name: str

    @property
    def is_authenticated(self) -> bool:
        """Say that someone is logged in: always."""
        return True

    @property
    def display_name(self) -> str:
        """The name shown for the user."""
        return self.name


class LoginSessionBackend(AuthenticationBackend):
    """Names the user whose live login session the request's cookie points to.

    A request without the cookie, or with an id that is unknown or whose login
    session has ended, stays anonymous; ``RequireLogin`` refuses it.
    """

    def __init__(self, login_sessions: LoginSessions | None) -> None:
        """Keep where the login sessions are.

        Args:
            login_sessions: The login sessions the server keeps; ``None`` for
                an application without a database, where nobody is logged in.
        """
        self.login_sessions = login_sessions

    async def authenticate(
        self, conn: HTTPConnection
    ) -> tuple[AuthCredentials, LoggedInUser] | None:
        """Name the user asking, when their login session is live.

        Args:
            conn: The request or WebSocket being answered.

        Returns:
            The user, or ``None`` when there is no live login session.

        Raises:
            sqlalchemy.exc.SQLAlchemyError: The database cannot be read, so
                nobody knows whether there is one: the server failed, and the
                login has not ended.
        """
        session_id = conn.cookies.get(LOGIN_SESSION_COOKIE)
        if not session_id or self.login_sessions is None:
            return None
        # Off the event loop, as everything that reaches the database.
        found = await run_in_threadpool(self.login_sessions.find, session_id)
        if found is None:
            return None
        user = LoggedInUser(user_id=found.user_id, name=found.name)
        return AuthCredentials(["authenticated"]), user


def set_login_session_cookie(
    response: Response, session_id: str, timeouts: LoginSessionTimeouts
) -> None:
    """Put a login session's id on a response, in the cookie the backend reads.

    Secure, HttpOnly, SameSite=Strict, the whole host (Path=/, no Domain), and
    kept by the browser until the absolute timeout, so that closing a
    home-screen app does not end the login
    (``docs/design/reference/browser-app-oauth-practice.md``, Session cookies).

    Args:
        response: The answer that ends the login.
        session_id: The id ``LoginSessions.begin`` gave.
        timeouts: When login sessions end; the absolute one is the cookie's lifetime.
    """
    response.set_cookie(
        LOGIN_SESSION_COOKIE,
        session_id,
        max_age=int(timeouts.absolute.total_seconds()),
        path="/",
        secure=True,
        httponly=True,
        samesite="strict",
    )


def clear_login_session_cookie(response: Response) -> None:
    """Tell the browser to drop the login session cookie, as logging out does.

    The attributes match ``set_login_session_cookie``'s, which a ``__Host-``
    cookie needs for the browser to accept the deletion.

    Args:
        response: The answer that ends the login session.
    """
    response.delete_cookie(
        LOGIN_SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="strict"
    )
