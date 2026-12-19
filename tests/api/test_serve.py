# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the ``rpg-tracker`` command that starts the server."""

from typing import TYPE_CHECKING

import httpx2
import pytest

from rpg_tracker.api.login import TRUSTED_PROXIES_VARIABLE
from rpg_tracker.api.serve import ROOT_PATH_VARIABLE, main

if TYPE_CHECKING:
    from fastapi import FastAPI

pytestmark = pytest.mark.small


def test_the_command_starts_uvicorn_with_proxy_headers_and_server_header_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # With proxy headers on, a request from loopback could set the client
    # address the login checks (docs/design/reference/uvicorn-proxy-headers.md).
    # Without the Server header, an answer names no server software.
    monkeypatch.setenv(TRUSTED_PROXIES_VARIABLE, "10.0.0.0/8")
    monkeypatch.delenv("RPG_TRACKER_DEV_USER", raising=False)
    monkeypatch.delenv(ROOT_PATH_VARIABLE, raising=False)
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


def test_the_command_passes_the_root_path_to_uvicorn(monkeypatch: pytest.MonkeyPatch) -> None:
    # uvicorn puts it in front of every path, and FastAPI builds the docs
    # page and the OpenAPI servers from it (docs/design/reference/asgi-root-path.md).
    monkeypatch.setenv(TRUSTED_PROXIES_VARIABLE, "10.0.0.0/8")
    monkeypatch.delenv("RPG_TRACKER_DEV_USER", raising=False)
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
    monkeypatch.setenv(TRUSTED_PROXIES_VARIABLE, "10.0.0.0/8")
    monkeypatch.delenv("RPG_TRACKER_DEV_USER", raising=False)
    monkeypatch.setenv(ROOT_PATH_VARIABLE, value)
    calls: list[object] = []
    with pytest.raises(SystemExit, match=ROOT_PATH_VARIABLE):
        main([], run=lambda app, **_kwargs: calls.append(app))
    assert calls == []


def test_the_command_does_not_start_without_the_proxy_range(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(TRUSTED_PROXIES_VARIABLE, raising=False)
    monkeypatch.delenv("RPG_TRACKER_DEV_USER", raising=False)
    calls: list[object] = []
    with pytest.raises(SystemExit, match=TRUSTED_PROXIES_VARIABLE):
        main([], run=lambda app, **_kwargs: calls.append(app))
    assert calls == []


@pytest.mark.anyio
async def test_the_command_starts_with_a_dev_name_and_no_proxy_range(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(TRUSTED_PROXIES_VARIABLE, raising=False)
    monkeypatch.delenv("RPG_TRACKER_CLIENT_DIR", raising=False)
    monkeypatch.delenv(ROOT_PATH_VARIABLE, raising=False)
    monkeypatch.setenv("RPG_TRACKER_DEV_USER", "dev")
    apps: list[FastAPI] = []
    main([], run=lambda app, **_kwargs: apps.append(app))
    assert len(apps) == 1
    transport = httpx2.ASGITransport(app=apps[0])
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as client:
        assert (await client.get("/api/me")).json() == {"name": "dev"}


@pytest.mark.parametrize("host", ["127.0.0.1", "127.0.0.2", "::1", "localhost"])
def test_the_command_starts_with_a_dev_name_on_a_loopback_host(
    monkeypatch: pytest.MonkeyPatch, host: str
) -> None:
    monkeypatch.delenv(TRUSTED_PROXIES_VARIABLE, raising=False)
    monkeypatch.delenv("RPG_TRACKER_CLIENT_DIR", raising=False)
    monkeypatch.delenv(ROOT_PATH_VARIABLE, raising=False)
    monkeypatch.setenv("RPG_TRACKER_DEV_USER", "dev")
    hosts: list[object] = []
    main(["--host", host], run=lambda _app, **kwargs: hosts.append(kwargs["host"]))
    assert hosts == [host]


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.168.1.5", "notebook.example.org"])  # noqa: S104 -- the address under test, not one the test listens on
def test_the_command_does_not_start_with_a_dev_name_beyond_loopback(
    monkeypatch: pytest.MonkeyPatch, host: str
) -> None:
    # Anyone who can reach the server would be the developer's name (T13).
    monkeypatch.delenv(TRUSTED_PROXIES_VARIABLE, raising=False)
    monkeypatch.delenv("RPG_TRACKER_CLIENT_DIR", raising=False)
    monkeypatch.setenv("RPG_TRACKER_DEV_USER", "dev")
    calls: list[object] = []
    with pytest.raises(SystemExit, match=r"RPG_TRACKER_DEV_USER.*loopback"):
        main(["--host", host], run=lambda app, **_kwargs: calls.append(app))
    assert calls == []


@pytest.mark.anyio
async def test_the_command_starts_the_notebooks_own_login_when_its_issuer_is_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(TRUSTED_PROXIES_VARIABLE, raising=False)
    monkeypatch.delenv("RPG_TRACKER_DEV_USER", raising=False)
    monkeypatch.delenv("RPG_TRACKER_CLIENT_DIR", raising=False)
    monkeypatch.delenv(ROOT_PATH_VARIABLE, raising=False)
    monkeypatch.setenv("RPG_TRACKER_OIDC_ISSUER", "https://login.example.org")
    monkeypatch.setenv("RPG_TRACKER_OIDC_CLIENT_ID", "rpg-tracker")
    monkeypatch.setenv("RPG_TRACKER_OIDC_CLIENT_SECRET", "s3cret")
    monkeypatch.setenv("RPG_TRACKER_PUBLIC_URL", "https://dnd.example.org")
    apps: list[FastAPI] = []
    main([], run=lambda app, **_kwargs: apps.append(app))
    transport = httpx2.ASGITransport(app=apps[0])
    async with httpx2.AsyncClient(
        transport=transport, base_url="https://dnd.example.org"
    ) as client:
        answer = await client.get("/", headers={"sec-fetch-mode": "navigate"})
    assert answer.headers["location"] == "https://dnd.example.org/api/login"


def test_the_command_does_not_start_with_two_logins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(TRUSTED_PROXIES_VARIABLE, "10.0.0.0/8")
    monkeypatch.delenv("RPG_TRACKER_DEV_USER", raising=False)
    monkeypatch.setenv("RPG_TRACKER_OIDC_ISSUER", "https://login.example.org")
    calls: list[object] = []
    with pytest.raises(SystemExit, match="RPG_TRACKER_OIDC_ISSUER"):
        main([], run=lambda app, **_kwargs: calls.append(app))
    assert calls == []
