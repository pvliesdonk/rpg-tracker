# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the notebook's own login does with its database, through the application.

Which user a login finds or adds is tested in ``tests/storage/test_users.py``,
and the login itself in ``test_oidc_login.py``.
"""

import logging
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING
from uuid import UUID

import anyio
import anyio.from_thread
import httpx2
import pytest
from sqlalchemy import event

from tests.fakes.oidc_provider import ISSUER
from tests.support.browser import PUBLIC_URL, Browser, oidc_login
from tests.support.database import rows
from tests.support.login import USER_ID_PATH, tell_user_ids
from whatshisname.api.app import CLIENT_DIR_VARIABLE, create_app
from whatshisname.api.login_sessions import LOGIN_SESSION_COOKIE
from whatshisname.storage.engines import Database
from whatshisname.storage.tables import USER

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Callable
    from contextlib import AbstractAsyncContextManager

    from tests.fakes.clock import FakeClock
    from tests.fakes.oidc_provider import FakeOidcProvider

    type BrowserAt = Callable[[Database], AbstractAsyncContextManager[Browser]]

# The login writes to a real database, from a thread.
pytestmark = [pytest.mark.medium, pytest.mark.anyio]


@pytest.fixture
def browser_at(
    monkeypatch: pytest.MonkeyPatch, provider: FakeOidcProvider, clock: FakeClock
) -> BrowserAt:
    """Opens a browser at a notebook that keeps its data in the database given."""
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)

    @asynccontextmanager
    async def open_browser(database: Database) -> AsyncIterator[Browser]:
        app = create_app(oidc_login(provider, clock), database)
        tell_user_ids(app)
        transport = httpx2.ASGITransport(app=app)
        async with httpx2.AsyncClient(transport=transport, base_url=PUBLIC_URL) as http:
            yield Browser(http, provider)

    return open_browser


async def test_a_request_says_which_recorded_user_it_is_from(
    browser_at: BrowserAt, database: Database
) -> None:
    async with browser_at(database) as browser:
        await browser.log_in()
        asking = (await browser.http.get(USER_ID_PATH)).json()
        named = (await browser.http.get("/api/me")).json()

    [user] = rows(database, USER)
    assert user["id"] == UUID(asking)
    assert named == {"name": "Alice"}


async def test_a_user_who_cannot_be_recorded_is_told_so_and_not_logged_in(
    browser_at: BrowserAt,
    database: Database,
    provider: FakeOidcProvider,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.WARNING, logger="whatshisname.api.oidc")
    # The reader's connections refuse to write, as a full disk would.
    unwritable = Database(writer=database.reader, reader=database.reader)

    async with browser_at(unwritable) as browser:
        answer = await browser.log_in()
        again = await browser.start()

    assert answer.status_code == 503
    assert "cannot save anything right now" in answer.text
    assert "Log in again" in answer.text
    assert LOGIN_SESSION_COOKIE not in browser.http.cookies
    assert again.status_code == 302, "taken for a login loop"
    # The operator reads what failed, not who logged in.
    assert "attempt to write a readonly database" in caplog.text
    for of_the_user in (ISSUER, provider.userinfo["sub"], "Alice"):
        assert of_the_user not in caplog.text


async def test_the_server_answers_others_while_a_login_waits_for_a_write(
    browser_at: BrowserAt, database: Database
) -> None:
    waiting = anyio.Event()
    answers: list[httpx2.Response] = []

    async def log_in(browser: Browser) -> None:
        answers.append(await browser.log_in())

    async with browser_at(database) as browser, anyio.create_task_group() as tasks:
        with database.writer.begin():
            # The login has a connection, and will wait for the write above.
            @event.listens_for(database.writer, "checkout")
            def tell(*_: object) -> None:
                anyio.from_thread.run_sync(waiting.set)

            tasks.start_soon(log_in, browser)
            with anyio.fail_after(5):
                await waiting.wait()
            health = await browser.http.get("/api/health")

    assert health.status_code == 200
    assert [answer.status_code for answer in answers] == [200]
