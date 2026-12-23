# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that starts the server for a developer."""

from typing import TYPE_CHECKING

import httpx2
import pytest

from scripts.developer_server import main
from whatshisname.api.app import CLIENT_DIR_VARIABLE
from whatshisname.api.serve import ROOT_PATH_VARIABLE

if TYPE_CHECKING:
    from fastapi import FastAPI

pytestmark = pytest.mark.small


@pytest.fixture(autouse=True)
def _no_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the settings of the shell that runs the tests out of the server."""
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    monkeypatch.delenv(ROOT_PATH_VARIABLE, raising=False)


def test_the_script_serves_on_loopback_with_the_options_of_the_package() -> None:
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


def test_the_script_takes_no_address_to_listen_on(capsys: pytest.CaptureFixture[str]) -> None:
    # Anyone who can reach the server is the fixed name (T13).
    calls: list[object] = []
    with pytest.raises(SystemExit):
        main(["--host", "0.0.0.0"], run=lambda app, **_kwargs: calls.append(app))  # noqa: S104 -- the address it must refuse
    assert "unrecognized arguments: --host" in capsys.readouterr().err
    assert calls == []


@pytest.mark.parametrize("name", ["", " "])
def test_the_script_takes_no_blank_name(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    # `make serve-api DEV_USER=` would otherwise log in a user with no name.
    calls: list[object] = []
    with pytest.raises(SystemExit):
        main(["--name", name], run=lambda app, **_kwargs: calls.append(app))
    assert "--name must not be blank" in capsys.readouterr().err
    assert calls == []


@pytest.mark.anyio
@pytest.mark.parametrize(("argv", "name"), [([], "dev"), (["--name", " zoë "], "zoë")])
async def test_every_request_is_from_the_fixed_name(argv: list[str], name: str) -> None:
    apps: list[FastAPI] = []
    main(argv, run=lambda app, **_kwargs: apps.append(app))
    transport = httpx2.ASGITransport(app=apps[0])
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as client:
        assert (await client.get("/api/me")).json() == {"name": name}
