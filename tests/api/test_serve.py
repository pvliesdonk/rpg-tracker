# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the ``rpg-tracker`` command that starts the server."""

import pytest

from rpg_tracker.api.login import TRUSTED_PROXIES_VARIABLE
from rpg_tracker.api.serve import main

pytestmark = pytest.mark.small


def test_the_command_starts_uvicorn_with_proxy_headers_and_server_header_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # With proxy headers on, a request from loopback could set the client
    # address the login checks (docs/design/reference/uvicorn-proxy-headers.md).
    # Without the Server header, an answer names no server software.
    monkeypatch.setenv(TRUSTED_PROXIES_VARIABLE, "10.0.0.0/8")
    calls: list[dict[str, object]] = []
    main(["--port", "8790"], run=lambda _app, **kwargs: calls.append(kwargs))
    assert calls == [
        {"host": "127.0.0.1", "port": 8790, "proxy_headers": False, "server_header": False},
    ]


def test_the_command_does_not_start_without_the_proxy_range(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(TRUSTED_PROXIES_VARIABLE, raising=False)
    calls: list[object] = []
    with pytest.raises(SystemExit, match=TRUSTED_PROXIES_VARIABLE):
        main([], run=lambda app, **_kwargs: calls.append(app))
    assert calls == []
