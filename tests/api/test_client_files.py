# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of how the server answers from the client's build.

The rules (which Cache-Control, whose Accept is a page) are small tests of
their functions. Serving reads the build from disk in a worker thread, so
the tests through the application are medium, with a build in ``tmp_path``.
"""

from typing import TYPE_CHECKING

import httpx2
import pytest

from rpg_tracker.api.app import CLIENT_DIR_VARIABLE, create_app
from rpg_tracker.api.client_files import (
    CACHE_FOREVER,
    FALLBACK_PAGE,
    REVALIDATE,
    accepts_html,
    cache_control,
)

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
    from pathlib import Path

# A browser's Accept header when it navigates, and when it loads a script.
NAVIGATION = {"accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
SCRIPT = {"accept": "*/*"}

PAGE = "<!doctype html><title>page</title>"
CHUNK = "export {};"


@pytest.mark.small
@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("_app/immutable/chunks/a1b2.js", CACHE_FOREVER),
        # Under _app/ but not immutable: SvelteKit fetches it to find a new build.
        ("_app/version.json", REVALIDATE),
    ],
    ids=["hashed-asset", "version-file"],
)
def test_only_hashed_assets_are_cached_forever(path: str, expected: str) -> None:
    assert cache_control(path) == expected


@pytest.mark.small
@pytest.mark.parametrize(
    "accept",
    [NAVIGATION["accept"], "application/xhtml+xml", "TEXT/HTML ; q=0.5", "text/html;q=zero"],
    ids=["browser", "xhtml", "case-and-spaces", "bad-quality-is-ignored"],
)
def test_html_named_with_a_quality_above_zero_is_a_page_request(accept: str) -> None:
    assert accepts_html(accept)


@pytest.mark.small
@pytest.mark.parametrize(
    "accept", ["text/html;q=0", "*/*", ""], ids=["refused", "anything", "absent"]
)
def test_html_refused_or_not_named_is_not_a_page_request(accept: str) -> None:
    assert not accepts_html(accept)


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
    transport = httpx2.ASGITransport(app=create_app())
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        yield http


@pytest.mark.medium
@pytest.mark.anyio
@pytest.mark.parametrize("path", ["/", "/entries/hooded-stranger"], ids=["root", "deep-link"])
async def test_a_navigation_outside_the_build_gets_the_fallback_page(
    served: httpx2.AsyncClient, path: str
) -> None:
    response = await served.get(path, headers=NAVIGATION)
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
async def test_a_missing_asset_is_a_404_not_the_page(served: httpx2.AsyncClient) -> None:
    # What a phone holding an old page asks for after the owner installs a new build.
    response = await served.get("/_app/immutable/chunks/gone.js", headers=SCRIPT)
    assert response.status_code == 404
    assert response.text != PAGE


@pytest.mark.medium
@pytest.mark.anyio
@pytest.mark.parametrize("path", ["/api", "/api/nope"], ids=["prefix", "under-prefix"])
async def test_an_unknown_api_path_is_a_json_404_even_for_a_navigation(
    served: httpx2.AsyncClient, path: str
) -> None:
    response = await served.get(path, headers=NAVIGATION)
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/json"


@pytest.mark.medium
@pytest.mark.anyio
async def test_a_wrong_method_on_an_api_route_is_still_a_405(served: httpx2.AsyncClient) -> None:
    response = await served.post("/api/version")
    assert response.status_code == 405


@pytest.mark.medium
@pytest.mark.anyio
async def test_a_write_outside_the_api_is_refused(served: httpx2.AsyncClient) -> None:
    response = await served.post("/entries", headers=NAVIGATION)
    assert response.status_code == 405


@pytest.mark.medium
@pytest.mark.anyio
async def test_the_api_still_answers_beside_the_build(served: httpx2.AsyncClient) -> None:
    response = await served.get("/api/version")
    assert response.status_code == 200


@pytest.mark.small
@pytest.mark.anyio
async def test_without_a_build_a_navigation_is_a_json_404(client: httpx2.AsyncClient) -> None:
    # Tests and `make serve-api` run the server without the client's build.
    response = await client.get("/", headers=NAVIGATION)
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/json"


@pytest.mark.medium
def test_a_missing_build_stops_the_server_from_starting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(CLIENT_DIR_VARIABLE, str(tmp_path / "absent"))
    with pytest.raises(RuntimeError, match="does not exist"):
        create_app()


@pytest.mark.medium
def test_a_build_without_its_fallback_page_stops_the_server_from_starting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(CLIENT_DIR_VARIABLE, str(tmp_path))
    with pytest.raises(RuntimeError, match=FALLBACK_PAGE):
        create_app()
