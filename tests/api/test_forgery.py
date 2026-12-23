# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the defence against a request forged by another site.

No route changes anything yet, so the rule is tested on a small application
of its own, and its place in the server through ``create_app``.
"""

from typing import TYPE_CHECKING

import httpx2
import pytest
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route

from tests.support.login import AS_DEVELOPER, NOTEBOOK_URL, WITHOUT_A_LOGIN_SESSION
from whatshisname.api.app import create_app
from whatshisname.api.forgery import REQUEST_HEADER, RefuseForgedRequests
from whatshisname.api.problems import FORGED_REQUEST, PROBLEM_MEDIA_TYPE

if TYPE_CHECKING:
    from starlette.requests import Request
    from starlette.types import ASGIApp, Message, Receive, Scope, Send

pytestmark = [pytest.mark.small, pytest.mark.anyio]

FROM_PAGE = {REQUEST_HEADER: "whatshisname"}


async def _answer(request: Request) -> PlainTextResponse:
    return PlainTextResponse(request.method)


def _guarded() -> ASGIApp:
    methods = ["GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE", "PROPFIND"]
    routes = [
        Route("/api/thing", _answer, methods=methods),
        Route("/page", _answer, methods=methods),
    ]
    return RefuseForgedRequests(Starlette(routes=routes))


async def _send(
    method: str, path: str = "/api/thing", headers: dict[str, str] | None = None
) -> httpx2.Response:
    transport = httpx2.ASGITransport(app=_guarded())
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        return await http.request(method, path, headers=headers or {})


@pytest.mark.parametrize("method", ["GET", "HEAD", "OPTIONS"])
async def test_a_safe_request_passes_without_the_header(method: str) -> None:
    response = await _send(method, headers={"Sec-Fetch-Site": "cross-site"})
    assert response.status_code == 200


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE", "PROPFIND"])
async def test_an_unsafe_request_without_the_header_is_refused(method: str) -> None:
    response = await _send(method)
    assert response.status_code == 403
    assert response.headers["content-type"] == PROBLEM_MEDIA_TYPE
    assert response.json() == {
        "type": FORGED_REQUEST,
        "title": "Not sent by the notebook's page",
        "status": 403,
    }
    assert response.headers["cache-control"] == "no-store"


async def test_an_unsafe_request_with_the_header_passes() -> None:
    response = await _send("POST", headers=FROM_PAGE)
    assert response.status_code == 200


async def test_an_unsafe_request_from_the_same_origin_passes() -> None:
    response = await _send("POST", headers=FROM_PAGE | {"Sec-Fetch-Site": "same-origin"})
    assert response.status_code == 200


@pytest.mark.parametrize("site", ["same-site", "cross-site", "none"])
async def test_an_unsafe_request_from_anywhere_else_is_refused_even_with_the_header(
    site: str,
) -> None:
    response = await _send("POST", headers=FROM_PAGE | {"Sec-Fetch-Site": site})
    assert response.status_code == 403


async def test_an_empty_header_is_no_header() -> None:
    response = await _send("POST", headers={REQUEST_HEADER: ""})
    assert response.status_code == 403


async def test_a_refusal_outside_the_api_is_plain_text() -> None:
    response = await _send("POST", "/page")
    assert response.status_code == 403
    assert response.headers["content-type"].startswith("text/plain")
    assert response.text == "Not sent by the notebook's page"


async def test_a_websocket_passes_untouched() -> None:
    called: list[Scope] = []

    async def app(scope: Scope, _receive: Receive, _send: Send) -> None:
        called.append(scope)

    async def receive() -> Message:
        return {"type": "websocket.connect"}

    async def send(_message: Message) -> None:
        return None

    scope = {"type": "websocket", "path": "/api/live", "headers": []}
    await RefuseForgedRequests(app)(scope, receive, send)

    assert called == [scope]


async def test_the_server_refuses_a_forged_request_after_the_login() -> None:
    transport = httpx2.ASGITransport(app=create_app(AS_DEVELOPER))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        forged = await http.post("/api/me")
        from_page = await http.post("/api/me", headers=FROM_PAGE)

    assert forged.status_code == 403
    # Past the defence, the route itself answers: it takes only GET.
    assert from_page.status_code == 405


async def test_a_request_without_a_login_is_refused_for_the_login_first() -> None:
    transport = httpx2.ASGITransport(app=create_app(WITHOUT_A_LOGIN_SESSION))
    async with httpx2.AsyncClient(transport=transport, base_url=NOTEBOOK_URL) as http:
        response = await http.post("/api/me")

    assert response.status_code == 401
