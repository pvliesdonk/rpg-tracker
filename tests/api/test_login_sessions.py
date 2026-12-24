# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of a login session's cookie, and of whom a request with one is from.

When a login session ends is tested in ``tests/storage/test_login_sessions.py``.
"""

import time
from datetime import timedelta
from typing import TYPE_CHECKING

import httpx2
import pytest
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import PlainTextResponse, Response
from starlette.routing import Route

from tests.fakes.clock import FakeClock
from whatshisname.api.login_sessions import (
    LOGIN_SESSION_COOKIE,
    LoginSessionBackend,
    LoginSessionTimeouts,
    set_login_session_cookie,
)
from whatshisname.storage.login_sessions import LoginSessions
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from collections.abc import Callable

    from starlette.requests import Request

    from whatshisname.storage.engines import Database

TIMEOUTS = LoginSessionTimeouts(idle=timedelta(hours=10), absolute=timedelta(hours=24))


@pytest.mark.small
def test_the_cookie_is_secure_httponly_strict_for_the_whole_host_until_the_absolute_time() -> None:
    response = Response()

    set_login_session_cookie(response, "the-id", TIMEOUTS)

    attributes = {
        part.strip().split("=")[0].lower() for part in response.headers["set-cookie"].split(";")[1:]
    }
    assert response.headers["set-cookie"].startswith(f"{LOGIN_SESSION_COOKIE}=the-id;")
    assert attributes == {"max-age", "path", "secure", "httponly", "samesite"}
    assert "Max-Age=86400" in response.headers["set-cookie"]
    assert "Path=/;" in response.headers["set-cookie"]
    assert "SameSite=strict" in response.headers["set-cookie"]


async def _who(login_sessions: LoginSessions | None, cookies: dict[str, str]) -> str:
    """Ask an application, with ``cookies``, whom the login session backend names."""

    async def who(request: Request) -> PlainTextResponse:
        user = request.user
        named = f"{user.display_name} {user.user_id}" if user.is_authenticated else "anonymous"
        return PlainTextResponse(named)

    middleware = [Middleware(AuthenticationMiddleware, backend=LoginSessionBackend(login_sessions))]
    app = Starlette(routes=[Route("/", who)], middleware=middleware)
    async with httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=app), base_url="https://testserver", cookies=cookies
    ) as http:
        return (await http.get("/")).text


@pytest.mark.medium
@pytest.mark.anyio
async def test_the_backend_names_the_user_whose_login_session_the_cookie_holds(
    database: Database,
) -> None:
    login_sessions = LoginSessions(database, idle=TIMEOUTS.idle, absolute=TIMEOUTS.absolute)
    alice = find_or_add_user(database, issuer="https://login.example", subject="a1b2")
    session_id = login_sessions.begin(user_id=alice, name="Alice")

    assert await _who(login_sessions, {LOGIN_SESSION_COOKIE: session_id}) == f"Alice {alice}"
    assert await _who(login_sessions, {LOGIN_SESSION_COOKIE: "not-an-id"}) == "anonymous"


# Small, so that the guard fails it when it starts a thread to read a database.
@pytest.mark.small
@pytest.mark.anyio
@pytest.mark.parametrize(
    "cookies",
    [{}, {LOGIN_SESSION_COOKIE: ""}, {LOGIN_SESSION_COOKIE: "an-id"}],
    ids=["no cookie", "empty cookie", "no database"],
)
async def test_the_backend_leaves_a_request_anonymous_without_a_look_in_a_database(
    cookies: dict[str, str],
) -> None:
    assert await _who(None, cookies) == "anonymous"


@pytest.mark.small
@pytest.mark.parametrize("clock", [time.monotonic, FakeClock()], ids=["monotonic", "fake"])
def test_a_clock_reads_floats_that_never_go_backwards(clock: Callable[[], float]) -> None:
    """The contract the fake clock shares with ``time.monotonic``."""
    first = clock()
    if isinstance(clock, FakeClock):
        clock.advance(1.5)

    assert isinstance(first, float)
    assert clock() >= first


@pytest.mark.small
def test_the_fake_clock_refuses_to_go_backwards() -> None:
    with pytest.raises(ValueError, match="never goes backwards"):
        FakeClock().advance(-1)
