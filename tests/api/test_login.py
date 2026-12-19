# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of who the server believes is asking, and what it refuses.

Each request is sent in process, with the peer address the transport gives
it, so the address the login checks is the one a test chooses.
"""

from ipaddress import ip_network
from typing import TYPE_CHECKING

import httpx2
import pytest
from starlette.authentication import UnauthenticatedUser
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.requests import HTTPConnection

from rpg_tracker.api.app import create_app
from rpg_tracker.api.forgery import REQUEST_HEADER
from rpg_tracker.api.login import DevLogin, LoginSettings, ProxyHeaderBackend, RequireLogin

if TYPE_CHECKING:
    from starlette.types import Message, Receive, Scope, Send

pytestmark = [pytest.mark.small, pytest.mark.anyio]

PROXY = "10.0.0.5"
STRANGER = "192.0.2.1"
SETTINGS = LoginSettings(trusted_proxies=(ip_network("10.0.0.0/8"),), user_header="Remote-User")


async def _get(
    path: str,
    peer: str,
    headers: list[tuple[str, str]] | None = None,
    settings: LoginSettings = SETTINGS,
    root_path: str = "",
) -> httpx2.Response:
    """Send one GET to a fresh application, as if from ``peer``, under ``root_path``."""
    transport = httpx2.ASGITransport(
        app=create_app(settings), client=(peer, 1234), root_path=root_path
    )
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        return await http.get(path, headers=headers or [])


async def test_a_request_from_the_proxy_with_a_name_is_answered() -> None:
    response = await _get("/api/version", PROXY, [("Remote-User", "alice")])
    assert response.status_code == 200


@pytest.mark.parametrize(
    ("peer", "headers"),
    [
        (STRANGER, [("Remote-User", "alice")]),
        (PROXY, []),
        (PROXY, [("Remote-User", "  ")]),
        (PROXY, [("Remote-User", "alice"), ("Remote-User", "bob")]),
        # Starlette's own TestClient names its peer this way.
        ("testclient", [("Remote-User", "alice")]),
    ],
    ids=["not-the-proxy", "no-name", "blank-name", "two-names", "peer-not-an-address"],
)
async def test_a_request_is_refused_unless_it_comes_from_the_proxy_with_one_name(
    peer: str, headers: list[tuple[str, str]]
) -> None:
    response = await _get("/api/version", peer, headers)
    assert response.status_code == 401
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"detail": "Not logged in"}
    assert response.headers["cache-control"] == "no-store"
    assert "location" not in response.headers


async def test_an_ipv4_mapped_peer_matches_its_ipv4_range() -> None:
    response = await _get("/api/version", "::ffff:10.0.0.5", [("Remote-User", "alice")])
    assert response.status_code == 200


async def test_health_answers_without_a_login() -> None:
    response = await _get("/api/health", STRANGER)
    assert response.status_code == 200
    assert response.json() == {"status": "up"}


async def test_under_a_root_path_health_still_answers_and_a_refusal_is_still_json() -> None:
    # uvicorn puts the root path in front of the request's path
    # (docs/design/reference/asgi-root-path.md).
    health = await _get("/tracker/api/health", STRANGER, root_path="/tracker")
    refused = await _get("/tracker/api/version", STRANGER, root_path="/tracker")
    assert health.status_code == 200
    assert refused.status_code == 401
    assert refused.headers["content-type"] == "application/json"


@pytest.mark.parametrize("path", ["/api/openapi.json", "/api/docs"])
async def test_the_api_description_and_docs_answer_without_a_login(path: str) -> None:
    response = await _get(path, STRANGER)
    assert response.status_code == 200


async def test_a_route_the_description_lists_is_still_refused_without_a_login() -> None:
    description = (await _get("/api/openapi.json", STRANGER)).json()
    assert "/api/me" in description["paths"]

    assert (await _get("/api/me", STRANGER)).status_code == 401


async def test_a_configured_header_name_is_the_one_believed() -> None:
    settings = LoginSettings(SETTINGS.trusted_proxies, user_header="X-Forwarded-User")
    refused = await _get("/api/version", PROXY, [("Remote-User", "alice")], settings)
    answered = await _get("/api/version", PROXY, [("X-Forwarded-User", "alice")], settings)
    assert (refused.status_code, answered.status_code) == (401, 200)


def _login_around(app_called: list[Scope]) -> AuthenticationMiddleware:
    """The login's two layers around an application that records each call."""

    async def app(scope: Scope, _receive: Receive, _send: Send) -> None:
        app_called.append(scope)

    guarded = RequireLogin(app, open_paths=frozenset({"/api/health"}))
    return AuthenticationMiddleware(guarded, backend=ProxyHeaderBackend(SETTINGS))


async def _call(app: AuthenticationMiddleware, scope: Scope) -> list[Message]:
    """Call ``app`` once with ``scope``, returning what it sent."""
    sent: list[Message] = []

    async def receive() -> Message:
        return {"type": "websocket.connect"}

    async def send(message: Message) -> None:
        sent.append(message)

    await app(scope, receive, send)
    return sent


async def test_a_peer_without_an_address_is_refused() -> None:
    # Behind a Unix socket the server gives no client address.
    called: list[Scope] = []
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/api/version",
        "raw_path": b"/api/version",
        "query_string": b"",
        "headers": [(b"remote-user", b"alice")],
        "client": None,
    }
    sent = await _call(_login_around(called), scope)
    assert called == []
    assert sent[0]["status"] == 401


async def test_a_websocket_without_a_login_is_closed() -> None:
    called: list[Scope] = []
    scope = {"type": "websocket", "path": "/api/live", "headers": [], "client": (STRANGER, 1)}
    sent = await _call(_login_around(called), scope)
    assert called == []
    assert sent == [{"type": "websocket.close", "code": 1008}]


async def _name_from(value: bytes) -> str | None:
    """The name the backend believes from one raw header value, sent by the proxy."""
    scope = {"type": "http", "headers": [(b"remote-user", value)], "client": (PROXY, 1)}
    result = await ProxyHeaderBackend(SETTINGS).authenticate(HTTPConnection(scope))
    return None if result is None else result[1].display_name


@pytest.mark.parametrize(
    ("value", "name"),
    [
        ("Zoë".encode(), "Zoë"),
        # Its last UTF-8 byte is A0, which latin-1 reads as a no-break space.
        ("Nicolà".encode(), "Nicolà"),
        (b"  alice\t", "alice"),
    ],
    ids=["utf-8", "utf-8-ending-in-a0", "spaces-around"],
)
async def test_the_name_is_read_as_utf8_and_stripped_of_spaces(value: bytes, name: str) -> None:
    assert await _name_from(value) == name


async def test_a_name_that_is_not_utf8_is_refused() -> None:
    assert await _name_from(b"\xff\xfe") is None


async def test_with_a_dev_login_every_request_is_the_fixed_name() -> None:
    # No proxy and no header: a developer's browser through the dev server.
    transport = httpx2.ASGITransport(app=create_app(DevLogin(name="dev")), client=("192.0.2.9", 1))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        response = await http.get("/api/me")
    assert response.json() == {"name": "dev"}


LOGIN_URL = "https://dnd.example.org/api/login"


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
    async def app(_scope: Scope, _receive: Receive, _send: Send) -> None:
        raise AssertionError

    guarded = RequireLogin(app, open_paths=frozenset(), login_url=LOGIN_URL)
    scope: Scope = {
        "type": "http",
        "method": method,
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [(name.encode(), value.encode()) for name, value in headers],
        "user": UnauthenticatedUser(),
    }
    sent: list[Message] = []

    async def receive() -> Message:
        return {"type": "http.request"}

    async def send(message: Message) -> None:
        sent.append(message)

    await guarded(scope, receive, send)
    assert sent[0]["status"] == status
    if status == 303:
        assert (b"location", LOGIN_URL.encode()) in sent[0]["headers"]


@pytest.mark.parametrize("login", [SETTINGS, DevLogin(name="Zoë")], ids=["proxy", "dev"])
async def test_logging_out_is_not_possible_without_the_notebooks_own_login(
    login: LoginSettings | DevLogin,
) -> None:
    transport = httpx2.ASGITransport(app=create_app(login), client=(PROXY, 1234))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        response = await http.post(
            "/api/logout", headers={"Remote-User": "alice", REQUEST_HEADER: "rpg-tracker"}
        )

    assert response.status_code == 404
    assert response.json() == {"detail": "This login has no logout"}
