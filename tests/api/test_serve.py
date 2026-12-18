# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the ``rpg-tracker`` command that starts the server."""

import pytest

from rpg_tracker.api.serve import main


@pytest.mark.small
def test_the_command_starts_uvicorn_with_proxy_headers_off() -> None:
    # With proxy headers on, a request from loopback could set the client
    # address the login checks (docs/design/reference/uvicorn-proxy-headers.md).
    calls: list[dict[str, object]] = []
    main(["--port", "8790"], run=lambda _app, **kwargs: calls.append(kwargs))
    assert calls == [{"host": "127.0.0.1", "port": 8790, "proxy_headers": False}]
