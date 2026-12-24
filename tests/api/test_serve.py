# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the ``whatshisname`` command that starts the server."""

from typing import TYPE_CHECKING

import httpx2
import pytest

from whatshisname.api.app import CLIENT_DIR_VARIABLE
from whatshisname.api.serve import ROOT_PATH_VARIABLE, main

if TYPE_CHECKING:
    from fastapi import FastAPI

pytestmark = pytest.mark.small


@pytest.fixture(autouse=True)
def _login_settings_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Set a complete login, and keep the shell's other settings out of the server."""
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    monkeypatch.delenv(ROOT_PATH_VARIABLE, raising=False)
    monkeypatch.setenv("WHATSHISNAME_OIDC_ISSUER", "https://login.example.org")
    monkeypatch.setenv("WHATSHISNAME_OIDC_CLIENT_ID", "whatshisname")
    monkeypatch.setenv("WHATSHISNAME_OIDC_CLIENT_SECRET", "s3cret")
    monkeypatch.setenv("WHATSHISNAME_PUBLIC_URL", "https://dnd.example.org")


def test_the_command_starts_uvicorn_with_proxy_headers_and_server_header_off() -> None:
    # With proxy headers on, a request from loopback could set the client
    # address and scheme the application sees
    # (docs/design/reference/uvicorn-proxy-headers.md).
    # Without the Server header, an answer names no server software.
    calls: list[dict[str, object]] = []
    main(["--port", "8790"], run=lambda _app, **kwargs: calls.append(kwargs))
    assert calls == [
        {
            "host": "127.0.0.1",
            "port": 8790,
            "proxy_headers": False,
            "server_header": False,
            "root_path": "",
        },
    ]


def test_the_command_listens_on_the_address_it_is_given() -> None:
    # The image listens beyond loopback, where the operator's proxy reaches it.
    hosts: list[object] = []
    main(["--host", "0.0.0.0"], run=lambda _app, **kwargs: hosts.append(kwargs["host"]))  # noqa: S104 -- the address under test, not one the test listens on
    assert hosts == ["0.0.0.0"]  # noqa: S104 -- as above


def test_the_command_passes_the_root_path_to_uvicorn(monkeypatch: pytest.MonkeyPatch) -> None:
    # uvicorn puts it in front of every path, and FastAPI builds the docs
    # page and the OpenAPI servers from it (docs/design/reference/asgi-root-path.md).
    monkeypatch.setenv(ROOT_PATH_VARIABLE, "/tracker")
    calls: list[dict[str, object]] = []
    main([], run=lambda _app, **kwargs: calls.append(kwargs))
    assert calls[0]["root_path"] == "/tracker"


@pytest.mark.parametrize("value", ["tracker", "/tracker/", "/"])
def test_the_command_does_not_start_with_a_root_path_uvicorn_would_mangle(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    # Without a leading slash the paths uvicorn builds lose theirs; with a
    # trailing one they gain "//". uvicorn checks neither.
    monkeypatch.setenv(ROOT_PATH_VARIABLE, value)
    calls: list[object] = []
    with pytest.raises(SystemExit, match=ROOT_PATH_VARIABLE):
        main([], run=lambda app, **_kwargs: calls.append(app))
    assert calls == []


def test_the_command_does_not_start_without_a_login(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("WHATSHISNAME_OIDC_ISSUER", raising=False)
    calls: list[object] = []
    with pytest.raises(SystemExit, match="WHATSHISNAME_OIDC_ISSUER is not set"):
        main([], run=lambda app, **_kwargs: calls.append(app))
    assert calls == []


@pytest.mark.anyio
async def test_the_command_starts_the_notebooks_own_login() -> None:
    apps: list[FastAPI] = []
    main([], run=lambda app, **_kwargs: apps.append(app))
    transport = httpx2.ASGITransport(app=apps[0])
    async with httpx2.AsyncClient(
        transport=transport, base_url="https://dnd.example.org"
    ) as client:
        answer = await client.get("/", headers={"sec-fetch-mode": "navigate"})
    assert answer.headers["location"] == "https://dnd.example.org/api/login"
