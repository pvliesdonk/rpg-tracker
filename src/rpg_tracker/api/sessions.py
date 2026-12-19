# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The notebook's own login sessions, kept in the server's memory.

A session is an id in a cookie and an entry here; nothing about the person
outlives the process. This is temporary on purpose: the domain's data will
decide what is stored about a person, not the login (decision record 0005).
How the parts behave: ``docs/design/login.md``, Sessions.
"""

import secrets
import time
from dataclasses import dataclass, replace
from datetime import timedelta
from typing import TYPE_CHECKING, Final

from starlette.authentication import AuthCredentials, AuthenticationBackend, BaseUser

if TYPE_CHECKING:
    from collections.abc import Callable

    from starlette.requests import HTTPConnection
    from starlette.responses import Response

SESSION_COOKIE: Final = "__Host-rpg-tracker-session"
"""The session cookie's name; ``__Host-`` makes a browser insist on Secure, Path=/ and no Domain."""

DEFAULT_IDLE: Final = timedelta(days=7)
"""How long a session lasts without a request, unless the operator says otherwise."""

DEFAULT_ABSOLUTE: Final = timedelta(days=30)
"""How long a session lasts after its login, used or not, unless the operator says otherwise."""

_ID_BYTES: Final = 32
"""256 random bits per session id; OWASP asks for at least 128 when generating your own."""


@dataclass(frozen=True)
class SessionTimeouts:
    """When a session ends.

    Attributes:
        idle: Time without a request after which a session ends.
        absolute: Time after the login after which a session ends, used or not.
    """

    idle: timedelta = DEFAULT_IDLE
    absolute: timedelta = DEFAULT_ABSOLUTE


@dataclass(frozen=True)
class Identity:
    """Who logged in, as the login service named them.

    Attributes:
        issuer: The login service's issuer.
        subject: The login service's subject for the person; with the
            issuer, what identifies them.
        name: The name shown for them.
    """

    issuer: str
    subject: str
    name: str


@dataclass(frozen=True)
class _Session:
    """One session: who it belongs to, when it began and when it was last used."""

    identity: Identity
    created: float
    last_used: float


class SessionStore:
    """The sessions the server keeps, each behind a random id.

    A session past its idle or absolute timeout is gone: finding it fails and
    making a new session drops it. The store lives as long as the process.
    """

    def __init__(
        self,
        timeouts: SessionTimeouts,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Start an empty store.

        Args:
            timeouts: When a session ends.
            clock: Seconds from any fixed point; ``time.monotonic``, replaced in tests.
        """
        self.timeouts = timeouts
        self._clock = clock
        self._sessions: dict[str, _Session] = {}

    def __len__(self) -> int:
        """Count the sessions held, ended ones not yet dropped included.

        Returns:
            How many sessions the store holds.
        """
        return len(self._sessions)

    def create(self, identity: Identity) -> str:
        """Begin a session under a fresh id, dropping every ended one.

        Args:
            identity: Who logged in.

        Returns:
            The new session's id, for the cookie.
        """
        now = self._clock()
        self._sessions = {
            key: session for key, session in self._sessions.items() if self._is_live(session, now)
        }
        session_id = secrets.token_urlsafe(_ID_BYTES)
        self._sessions[session_id] = _Session(identity=identity, created=now, last_used=now)
        return session_id

    def find(self, session_id: str) -> Identity | None:
        """Look a session up and count this as a use of it.

        Args:
            session_id: The id from the cookie.

        Returns:
            Who the session belongs to, or ``None`` when the id is unknown or
            the session has ended; an ended session is dropped.
        """
        session = self._sessions.get(session_id)
        if session is None:
            return None
        now = self._clock()
        if not self._is_live(session, now):
            del self._sessions[session_id]
            return None
        self._sessions[session_id] = replace(session, last_used=now)
        return session.identity

    def end(self, session_id: str) -> None:
        """End a session now, as logging out does; an unknown id is ignored.

        Args:
            session_id: The id from the cookie.
        """
        self._sessions.pop(session_id, None)

    def _is_live(self, session: _Session, now: float) -> bool:
        """Tell whether a session is inside both of its timeouts at ``now``."""
        idle = self.timeouts.idle.total_seconds()
        absolute = self.timeouts.absolute.total_seconds()
        return now - session.last_used < idle and now - session.created < absolute


class LoggedInPerson(BaseUser):
    """The person a session belongs to, as Starlette's ``request.user``."""

    def __init__(self, identity: Identity) -> None:
        """Keep who logged in.

        Args:
            identity: Who the session belongs to; kept as ``person``, since
                Starlette's ``BaseUser.identity`` is a string of its own.
        """
        self.person = identity

    @property
    def is_authenticated(self) -> bool:
        """Say that someone is logged in: always."""
        return True

    @property
    def display_name(self) -> str:
        """The name shown for the person."""
        return self.person.name


class SessionBackend(AuthenticationBackend):
    """Names the person whose live session the request's cookie points to.

    A request without the cookie, or with an id the store does not hold or
    holds an ended session for, stays anonymous; ``RequireLogin`` refuses it.
    """

    def __init__(self, store: SessionStore) -> None:
        """Keep the store.

        Args:
            store: The sessions the server keeps.
        """
        self.store = store

    async def authenticate(
        self, conn: HTTPConnection
    ) -> tuple[AuthCredentials, LoggedInPerson] | None:
        """Name the person asking, when their session is live.

        Args:
            conn: The request or WebSocket being answered.

        Returns:
            The person, or ``None`` when there is no live session.
        """
        session_id = conn.cookies.get(SESSION_COOKIE)
        if not session_id:
            return None
        identity = self.store.find(session_id)
        if identity is None:
            return None
        return AuthCredentials(["authenticated"]), LoggedInPerson(identity)


def set_session_cookie(response: Response, session_id: str, timeouts: SessionTimeouts) -> None:
    """Put a session's id on a response, in the cookie the backend reads.

    Secure, HttpOnly, SameSite=Strict, the whole host (Path=/, no Domain), and
    kept by the browser until the absolute timeout, so that closing a
    home-screen app does not end the login
    (``docs/design/reference/browser-app-oauth-practice.md``, Session cookies).

    Args:
        response: The answer that ends the login.
        session_id: The id ``SessionStore.create`` gave.
        timeouts: The store's timeouts; the absolute one is the cookie's lifetime.
    """
    response.set_cookie(
        SESSION_COOKIE,
        session_id,
        max_age=int(timeouts.absolute.total_seconds()),
        path="/",
        secure=True,
        httponly=True,
        samesite="strict",
    )


def clear_session_cookie(response: Response) -> None:
    """Tell the browser to drop the session cookie, as logging out does.

    The attributes match ``set_session_cookie``'s, which a ``__Host-``
    cookie needs for the browser to accept the deletion.

    Args:
        response: The answer that ends the session.
    """
    response.delete_cookie(SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="strict")
