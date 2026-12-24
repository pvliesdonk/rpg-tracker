# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the notebook's own login sessions: when they end, and who a cookie names."""

import time
from datetime import timedelta
from typing import TYPE_CHECKING
from uuid import uuid7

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
    LoggedInUser,
    LoginSessionBackend,
    LoginSessionStore,
    LoginSessionTimeouts,
    set_login_session_cookie,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from starlette.requests import Request

pytestmark = pytest.mark.small

ALICE = LoggedInUser(user_id=uuid7(), name="Alice")
HOUR = 3600.0
TIMEOUTS = LoginSessionTimeouts(idle=timedelta(hours=10), absolute=timedelta(hours=24))


def _store(clock: FakeClock) -> LoginSessionStore:
    """A store with a ten-hour idle and a one-day absolute timeout, on ``clock``."""
    return LoginSessionStore(TIMEOUTS, clock=clock)


def test_a_new_login_session_is_found_by_its_id() -> None:
    store = _store(FakeClock())

    assert store.find(store.create(ALICE)) == ALICE


def test_every_login_gets_a_fresh_unguessable_id() -> None:
    store = _store(FakeClock())

    first, second = store.create(ALICE), store.create(ALICE)

    assert first != second
    # token_urlsafe(32): 43 characters of base64url, 256 bits.
    assert len(first) == len(second) == 43


def test_an_unknown_id_names_nobody() -> None:
    store = _store(FakeClock())
    store.create(ALICE)

    assert store.find("not-a-session") is None


def test_a_login_session_ends_after_its_idle_time_without_a_request() -> None:
    clock = FakeClock()
    store = _store(clock)
    session_id = store.create(ALICE)

    clock.advance(10 * HOUR)

    assert store.find(session_id) is None


def test_each_request_starts_the_idle_time_again() -> None:
    clock = FakeClock()
    store = _store(clock)
    session_id = store.create(ALICE)

    clock.advance(9 * HOUR)
    store.find(session_id)
    clock.advance(9 * HOUR)

    assert store.find(session_id) == ALICE


def test_a_login_session_in_use_still_ends_at_its_absolute_time() -> None:
    clock = FakeClock()
    store = _store(clock)
    session_id = store.create(ALICE)
    for _ in range(3):
        clock.advance(8 * HOUR)
        store.find(session_id)

    # 24 hours after the login, used eight hours ago.
    assert store.find(session_id) is None


def test_making_a_login_session_drops_the_ended_ones() -> None:
    clock = FakeClock()
    store = _store(clock)
    store.create(ALICE)
    clock.advance(10 * HOUR)

    store.create(ALICE)

    assert len(store) == 1


def test_finding_an_ended_login_session_drops_it() -> None:
    clock = FakeClock()
    store = _store(clock)
    session_id = store.create(ALICE)
    clock.advance(10 * HOUR)
    store.find(session_id)

    assert len(store) == 0


def test_an_ended_login_session_is_no_longer_found() -> None:
    store = _store(FakeClock())
    session_id = store.create(ALICE)

    store.end(session_id)

    assert store.find(session_id) is None
    assert len(store) == 0


def test_ending_an_unknown_login_session_does_nothing() -> None:
    store = _store(FakeClock())
    store.create(ALICE)

    store.end("not-a-session")

    assert len(store) == 1


def test_the_store_reads_the_monotonic_clock_by_default() -> None:
    store = LoginSessionStore(TIMEOUTS)

    assert store.find(store.create(ALICE)) == ALICE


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


def _app(store: LoginSessionStore) -> Starlette:
    """An application that answers who the login session backend names."""

    async def who(request: Request) -> PlainTextResponse:
        user = request.user
        named = f"{user.display_name} {user.user_id}" if user.is_authenticated else "anonymous"
        return PlainTextResponse(named)

    middleware = [Middleware(AuthenticationMiddleware, backend=LoginSessionBackend(store))]
    return Starlette(routes=[Route("/", who)], middleware=middleware)


async def _who(store: LoginSessionStore, cookies: dict[str, str]) -> str:
    """Ask the application who is asking, with ``cookies``."""
    transport = httpx2.ASGITransport(app=_app(store))
    async with httpx2.AsyncClient(
        transport=transport, base_url="https://testserver", cookies=cookies
    ) as http:
        return (await http.get("/")).text


@pytest.mark.anyio
async def test_the_backend_names_the_user_whose_login_session_the_cookie_holds() -> None:
    store = _store(FakeClock())

    named = await _who(store, {LOGIN_SESSION_COOKIE: store.create(ALICE)})

    assert named == f"Alice {ALICE.user_id}"


@pytest.mark.anyio
@pytest.mark.parametrize(
    "cookies",
    [{}, {LOGIN_SESSION_COOKIE: ""}, {LOGIN_SESSION_COOKIE: "not-a-session"}],
    ids=["no cookie", "empty cookie", "unknown id"],
)
async def test_the_backend_leaves_a_request_without_a_live_login_session_anonymous(
    cookies: dict[str, str],
) -> None:
    store = _store(FakeClock())
    store.create(ALICE)

    assert await _who(store, cookies) == "anonymous"


@pytest.mark.anyio
async def test_the_backend_leaves_an_ended_login_session_anonymous() -> None:
    clock = FakeClock()
    store = _store(clock)
    session_id = store.create(ALICE)
    clock.advance(24 * HOUR)

    assert await _who(store, {LOGIN_SESSION_COOKIE: session_id}) == "anonymous"


@pytest.mark.parametrize("clock", [time.monotonic, FakeClock()], ids=["monotonic", "fake"])
def test_a_clock_reads_floats_that_never_go_backwards(clock: Callable[[], float]) -> None:
    """The contract the fake clock shares with ``time.monotonic``."""
    first = clock()
    if isinstance(clock, FakeClock):
        clock.advance(1.5)

    assert isinstance(first, float)
    assert clock() >= first


def test_the_fake_clock_refuses_to_go_backwards() -> None:
    with pytest.raises(ValueError, match="never goes backwards"):
        FakeClock().advance(-1)
