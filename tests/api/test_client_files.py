# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of how the server answers from the client's build.

Which Cache-Control an answer gets is a small test of the middleware around
a stub application. Serving reads the build from disk in a worker thread, so
the tests through the application are medium, with a build in ``tmp_path``.
"""

from typing import TYPE_CHECKING

import httpx2
import pytest
from starlette.responses import Response

from rpg_tracker.api.app import CLIENT_DIR_VARIABLE, create_app
from rpg_tracker.api.client_files import (
    CACHE_FOREVER,
    FALLBACK_PAGE,
    REVALIDATE,
    ClientCacheControl,
    cache_control,
)
from rpg_tracker.api.forgery import REQUEST_HEADER
from rpg_tracker.api.oidc import OidcLogin
from tests.fakes.oidc_provider import CLIENT_ID, CLIENT_SECRET, ISSUER
from tests.support.login import AS_DEVELOPER

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
    from pathlib import Path

    from starlette.types import Receive, Scope, Send

# A browser's Accept header when it navigates, and what a script or the API
# client's fetch() sends.
NAVIGATION = {"accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
SCRIPT = {"accept": "*/*"}

PAGE = "<!doctype html><title>page</title>"
PUBLIC_URL = "https://notebook.example.org"
CHUNK = "export {};"
SCRIPT_TYPE = "text/javascript; charset=utf-8"
PAGE_TYPE = "text/html; charset=utf-8"


@pytest.mark.small
@pytest.mark.parametrize(
    ("path", "content_type", "expected"),
    [
        ("_app/immutable/chunks/a1b2.js", SCRIPT_TYPE, CACHE_FOREVER),
        # Under _app/ but not immutable: SvelteKit fetches it to find a new build.
        ("_app/version.json", "application/json", REVALIDATE),
        # app.frontend() answers a navigation to a missing chunk with the page.
        ("_app/immutable/chunks/future.js", PAGE_TYPE, REVALIDATE),
        ("_app/immutable/chunks/future.js", "TEXT/HTML", REVALIDATE),
        ("_app/immutable/chunks/a1b2.js", "", REVALIDATE),
    ],
    ids=["hashed-asset", "version-file", "page-under-a-chunks-name", "page-in-capitals", "no-type"],
)
def test_only_hashed_files_are_cached_forever(path: str, content_type: str, expected: str) -> None:
    assert cache_control(path, content_type) == expected


def _answering(status: int, media_type: str = SCRIPT_TYPE) -> ClientCacheControl:
    """The middleware around an application that answers every request alike."""

    async def app(scope: Scope, receive: Receive, send: Send) -> None:
        response = Response("answer", status_code=status, media_type=media_type)
        await response(scope, receive, send)

    return ClientCacheControl(app)


async def _get(
    app: ClientCacheControl, path: str, accept: str = "*/*", root_path: str = ""
) -> httpx2.Response:
    """Send one GET for ``path`` to ``app``, in process, under ``root_path``."""
    transport = httpx2.ASGITransport(app=app, root_path=root_path)
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        return await http.get(path, headers={"accept": accept})


@pytest.mark.small
@pytest.mark.anyio
async def test_a_file_of_the_build_gets_its_cache_control() -> None:
    response = await _get(_answering(200), "/_app/immutable/chunks/a1b2.js")
    assert response.headers["cache-control"] == CACHE_FOREVER


@pytest.mark.small
@pytest.mark.anyio
async def test_the_answers_type_decides_not_the_requests_accept() -> None:
    # A page under a chunk's name, whatever Accept the request sent.
    response = await _get(_answering(200, PAGE_TYPE), "/_app/immutable/chunks/future.js")
    assert response.headers["cache-control"] == REVALIDATE


@pytest.mark.small
@pytest.mark.anyio
async def test_a_not_modified_answer_is_revalidated() -> None:
    # It has no Content-Type to decide by, and may stand for the page.
    response = await _get(_answering(304), "/_app/immutable/chunks/a1b2.js")
    assert response.headers["cache-control"] == REVALIDATE


@pytest.mark.small
@pytest.mark.anyio
@pytest.mark.parametrize("status", [200, 404], ids=["answered", "error"])
async def test_an_answer_outside_the_api_varies_with_accept(status: int) -> None:
    # app.frontend() chooses between a file, the page and a 404 by Accept.
    response = await _get(_answering(status), "/entries/hooded-stranger")
    assert response.headers["vary"] == "Accept"


@pytest.mark.small
@pytest.mark.anyio
async def test_an_error_outside_the_api_gets_no_cache_control() -> None:
    response = await _get(_answering(404), "/_app/immutable/chunks/gone.js")
    assert "cache-control" not in response.headers


@pytest.mark.small
@pytest.mark.anyio
@pytest.mark.parametrize("path", ["/api", "/api/version"], ids=["prefix", "under-prefix"])
async def test_an_api_answer_is_left_alone(path: str) -> None:
    response = await _get(_answering(200), path)
    assert "cache-control" not in response.headers
    assert "vary" not in response.headers


@pytest.mark.small
@pytest.mark.anyio
async def test_under_a_root_path_the_api_is_still_told_apart_from_the_build() -> None:
    # uvicorn puts the root path in front of the request's path
    # (docs/design/reference/asgi-root-path.md).
    chunk = "/tracker/_app/immutable/chunks/a1b2.js"
    api = await _get(_answering(200), "/tracker/api/version", root_path="/tracker")
    build = await _get(_answering(200), chunk, root_path="/tracker")
    assert "cache-control" not in api.headers
    assert build.headers["cache-control"] == CACHE_FOREVER


@pytest.mark.small
@pytest.mark.anyio
async def test_without_a_build_a_navigation_is_a_json_404(client: httpx2.AsyncClient) -> None:
    # Tests and `make serve-api` run the server without the client's build.
    response = await client.get("/", headers=NAVIGATION)
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/json"


@pytest.fixture
def build(tmp_path: Path) -> Path:
    """A build shaped like the client's: the fallback page and one hashed chunk."""
    (tmp_path / FALLBACK_PAGE).write_text(PAGE)
    chunks = tmp_path / "_app" / "immutable" / "chunks"
    chunks.mkdir(parents=True)
    (chunks / "a1b2.js").write_text(CHUNK)
    return tmp_path


@pytest.fixture
async def served(build: Path, monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[httpx2.AsyncClient]:
    """A client of the application configured to serve ``build``."""
    monkeypatch.setenv(CLIENT_DIR_VARIABLE, str(build))
    transport = httpx2.ASGITransport(app=create_app(AS_DEVELOPER))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        yield http


@pytest.mark.medium
@pytest.mark.anyio
async def test_a_deep_link_gets_the_fallback_page_to_revalidate(
    served: httpx2.AsyncClient,
) -> None:
    response = await served.get("/entries/hooded-stranger", headers=NAVIGATION)
    assert response.status_code == 200
    assert response.text == PAGE
    assert response.headers["cache-control"] == REVALIDATE


@pytest.mark.medium
@pytest.mark.anyio
async def test_a_hashed_asset_is_served_and_cached_forever(served: httpx2.AsyncClient) -> None:
    response = await served.get("/_app/immutable/chunks/a1b2.js", headers=SCRIPT)
    assert response.status_code == 200
    assert response.text == CHUNK
    assert response.headers["cache-control"] == CACHE_FOREVER


@pytest.mark.medium
@pytest.mark.anyio
async def test_a_navigation_to_a_missing_chunk_gets_the_page_to_revalidate(
    served: httpx2.AsyncClient,
) -> None:
    response = await served.get("/_app/immutable/chunks/future.js", headers=NAVIGATION)
    assert response.text == PAGE
    assert response.headers["cache-control"] == REVALIDATE


@pytest.mark.medium
@pytest.mark.anyio
async def test_a_missing_asset_is_a_404_not_the_page(served: httpx2.AsyncClient) -> None:
    # What a phone holding an old page asks for after the owner installs a new build.
    response = await served.get("/_app/immutable/chunks/gone.js", headers=SCRIPT)
    assert response.status_code == 404
    assert response.text != PAGE


@pytest.mark.medium
@pytest.mark.anyio
async def test_the_api_clients_unknown_path_is_still_a_json_404(
    served: httpx2.AsyncClient,
) -> None:
    response = await served.get("/api/nope", headers=SCRIPT)
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/json"


@pytest.mark.medium
@pytest.mark.anyio
async def test_a_wrong_method_on_an_api_route_is_still_a_405(served: httpx2.AsyncClient) -> None:
    # Sent as the page would: without the header, the forged-request defence answers first.
    response = await served.post("/api/version", headers={REQUEST_HEADER: "rpg-tracker"})
    assert response.status_code == 405


@pytest.mark.medium
@pytest.mark.anyio
async def test_the_api_still_answers_beside_the_build(served: httpx2.AsyncClient) -> None:
    response = await served.get("/api/version")
    assert response.status_code == 200


@pytest.mark.medium
def test_a_missing_build_stops_the_server_from_starting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(CLIENT_DIR_VARIABLE, str(tmp_path / "absent"))
    with pytest.raises(RuntimeError, match="does not exist"):
        create_app(AS_DEVELOPER)


@pytest.mark.medium
def test_a_build_without_its_fallback_page_stops_the_server_from_starting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(CLIENT_DIR_VARIABLE, str(tmp_path))
    with pytest.raises(RuntimeError, match=FALLBACK_PAGE):
        create_app(AS_DEVELOPER)


@pytest.mark.medium
@pytest.mark.anyio
async def test_the_page_is_not_served_without_a_login(
    build: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(CLIENT_DIR_VARIABLE, str(build))
    # The notebook's own login; the login service is never reached.
    login = OidcLogin(
        issuer=ISSUER, client_id=CLIENT_ID, client_secret=CLIENT_SECRET, public_url=PUBLIC_URL
    )
    transport = httpx2.ASGITransport(app=create_app(login))
    async with httpx2.AsyncClient(transport=transport, base_url=PUBLIC_URL) as http:
        response = await http.get("/", headers=NAVIGATION)
    assert response.status_code == 303
    assert response.headers["location"] == PUBLIC_URL + "/api/login"
    assert PAGE not in response.text
