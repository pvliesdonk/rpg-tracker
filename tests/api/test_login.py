# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of what the server refuses without a login, and of a developer's fixed name.

``RequireLogin`` is tested on its own, with the user the authentication
layer would have left on the scope; its place in the server through
``create_app``.
"""

from typing import TYPE_CHECKING

import httpx2
import pytest
from starlette.authentication import SimpleUser, UnauthenticatedUser

from tests.support.login import AS_DEVELOPER, NOTEBOOK_URL, WITHOUT_A_LOGIN_SESSION, HeaderLogin
from whatshisname.api.app import create_app
from whatshisname.api.forgery import REQUEST_HEADER
from whatshisname.api.login import OPEN_PATHS, RequireLogin

if TYPE_CHECKING:
    from starlette.authentication import BaseUser
    from starlette.types import Message, Receive, Scope, Send

pytestmark = [pytest.mark.small, pytest.mark.anyio]

LOGIN_URL = "https://dnd.example.org/api/login"


def _scope(  # noqa: PLR0913 -- one keyword per part of the scope a test varies
    path: str,
    *,
    kind: str = "http",
    method: str = "GET",
    root_path: str = "",
    headers: list[tuple[str, str]] | None = None,
    user: BaseUser | None = None,
) -> Scope:
    """A request's scope as ``RequireLogin`` receives it, anonymous unless a user is given."""
    return {
        "type": kind,
        "method": method,
        "path": root_path + path,
        "raw_path": (root_path + path).encode(),
        "root_path": root_path,
        "query_string": b"",
        "headers": [(name.encode(), value.encode()) for name, value in headers or []],
        "user": user or UnauthenticatedUser(),
    }


async def _guard(scope: Scope, login_url: str | None = None) -> tuple[list[Scope], list[Message]]:
    """Pass ``scope`` through ``RequireLogin``: what reached the application, and what was sent."""
    called: list[Scope] = []
    sent: list[Message] = []

    async def app(inner: Scope, _receive: Receive, _send: Send) -> None:
        called.append(inner)

    async def receive() -> Message:
        return {"type": "http.request"}

    async def send(message: Message) -> None:
        sent.append(message)

    await RequireLogin(app, open_paths=OPEN_PATHS, login_url=login_url)(scope, receive, send)
    return called, sent


def _header(message: Message, name: str) -> str | None:
    """One header of a response's start, or ``None``."""
    values = [value.decode() for key, value in message["headers"] if key == name.encode()]
    return values[0] if values else None


async def test_a_request_with_a_login_is_passed_on() -> None:
    scope = _scope("/api/version", user=SimpleUser("alice"))
    called, _sent = await _guard(scope)
    assert called == [scope]


async def test_an_api_request_without_a_login_is_refused_with_json_kept_by_no_cache() -> None:
    called, sent = await _guard(_scope("/api/version"))
    assert called == []
    assert sent[0]["status"] == 401
    assert _header(sent[0], "content-type") == "application/json"
    assert _header(sent[0], "cache-control") == "no-store"
    assert _header(sent[0], "location") is None
    assert sent[1]["body"] == b'{"detail":"Not logged in"}'


async def test_a_page_request_without_a_login_is_refused_with_text() -> None:
    _called, sent = await _guard(_scope("/notes"))
    assert sent[0]["status"] == 401
    assert _header(sent[0], "content-type") == "text/plain; charset=utf-8"


@pytest.mark.parametrize("path", sorted(OPEN_PATHS))
async def test_an_open_path_is_passed_on_without_a_login(path: str) -> None:
    called, _sent = await _guard(_scope(path))
    assert len(called) == 1


async def test_the_tab_icon_is_passed_on_without_a_login() -> None:
    # The path the client's build and its link give the icon: a browser may
    # ask for it without the login's cookie (#50).
    called, _sent = await _guard(_scope("/favicon.svg"))
    assert len(called) == 1


async def test_the_home_screen_icon_is_passed_on_without_a_login() -> None:
    # The path the client's build and its link give an iPhone's icon, which
    # Safari's engine fetches without the login's cookie (#296).
    called, _sent = await _guard(_scope("/apple-touch-icon.png"))
    assert len(called) == 1


async def test_under_a_root_path_an_open_path_is_still_open_and_a_refusal_still_json() -> None:
    # uvicorn puts the root path in front of the request's path
    # (docs/design/reference/asgi-root-path.md).
    open_path, _sent = await _guard(_scope("/api/health", root_path="/tracker"))
    _called, refused = await _guard(_scope("/api/version", root_path="/tracker"))
    assert len(open_path) == 1
    assert _header(refused[0], "content-type") == "application/json"


async def test_a_websocket_without_a_login_is_closed() -> None:
    called, sent = await _guard(_scope("/api/live", kind="websocket"))
    assert called == []
    assert sent == [{"type": "websocket.close", "code": 1008}]


@pytest.mark.parametrize(
    ("method", "path", "headers", "status"),
    [
        ("GET", "/", [("sec-fetch-mode", "navigate")], 303),
        ("GET", "/", [("accept", "text/html,application/xhtml+xml")], 303),
        ("GET", "/", [("sec-fetch-mode", "no-cors"), ("accept", "text/html")], 401),
        ("GET", "/_app/start.js", [("accept", "*/*")], 401),
        ("POST", "/", [("sec-fetch-mode", "navigate")], 401),
        ("GET", "/api/me", [("sec-fetch-mode", "navigate")], 401),
    ],
    ids=[
        "navigation",
        "navigation-without-fetch-metadata",
        "asset-asking-for-html",
        "script-without-fetch-metadata",
        "form-post",
        "navigation-to-the-api",
    ],
)
async def test_with_a_login_url_only_a_page_navigation_is_sent_to_log_in(
    method: str, path: str, headers: list[tuple[str, str]], status: int
) -> None:
    called, sent = await _guard(_scope(path, method=method, headers=headers), login_url=LOGIN_URL)
    assert called == []
    assert sent[0]["status"] == status
    if status == 303:
        assert _header(sent[0], "location") == LOGIN_URL


async def test_a_route_the_description_lists_is_still_refused_without_a_login() -> None:
    transport = httpx2.ASGITransport(app=create_app(WITHOUT_A_LOGIN_SESSION))
    async with httpx2.AsyncClient(transport=transport, base_url=NOTEBOOK_URL) as http:
        description = (await http.get("/api/openapi.json")).json()
        refused = await http.get("/api/me")

    assert "/api/me" in description["paths"]
    assert refused.status_code == 401


async def test_with_a_dev_login_every_request_is_the_fixed_name() -> None:
    # No login service and no header: a developer's browser through the dev server.
    transport = httpx2.ASGITransport(app=create_app(AS_DEVELOPER), client=("192.0.2.9", 1))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        response = await http.get("/api/me")
    assert response.json() == {"name": "alice"}


async def test_logging_out_is_not_possible_with_a_dev_login() -> None:
    transport = httpx2.ASGITransport(app=create_app(AS_DEVELOPER))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        response = await http.post("/api/logout", headers={REQUEST_HEADER: "whatshisname"})

    assert response.status_code == 404
    assert response.json() == {"detail": "This login has no logout"}


async def test_the_application_takes_a_login_made_outside_the_package() -> None:
    transport = httpx2.ASGITransport(app=create_app(HeaderLogin()))
    zoe = {"x-test-user": "zoe", REQUEST_HEADER: "whatshisname"}
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        refused = await http.get("/api/me")
        named = await http.get("/api/me", headers=zoe)
        logged_out = await http.post("/api/logout", headers=zoe)

    assert refused.status_code == 401
    assert named.json() == {"name": "zoe"}
    assert logged_out.json() == {"logged out": "zoe"}
