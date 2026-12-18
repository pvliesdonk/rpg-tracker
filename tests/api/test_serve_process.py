# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the ``rpg-tracker`` command as a running process.

The in-process tests never pass through uvicorn, so only a real server can
show that a request's ``X-Forwarded-For`` cannot choose the address the
login checks (docs/design/reference/uvicorn-proxy-headers.md).
"""

import os
import selectors
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING

import httpx2
import pytest

if TYPE_CHECKING:
    from collections.abc import Iterator

pytestmark = pytest.mark.medium

STARTED = "Application startup complete"
START_TIMEOUT = 30.0


def _free_port() -> int:
    """A port nothing listens on now."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def _wait_for_start(server: subprocess.Popen[str]) -> None:
    """Read the server's log until it has started, or fail at the deadline."""
    assert server.stderr is not None
    deadline = time.monotonic() + START_TIMEOUT
    with selectors.DefaultSelector() as selector:
        selector.register(server.stderr, selectors.EVENT_READ)
        while (left := deadline - time.monotonic()) > 0:
            if not selector.select(timeout=left):
                break
            line = server.stderr.readline()
            if not line:
                break
            if STARTED in line:
                return
    pytest.fail(f"rpg-tracker did not start within {START_TIMEOUT} s")


@pytest.fixture
def server_url() -> Iterator[str]:
    """A running ``rpg-tracker`` that trusts only 10.0.0.0/8 as its proxy."""
    port = _free_port()
    command = Path(sys.executable).parent / "rpg-tracker"
    environment = {**os.environ, "RPG_TRACKER_TRUSTED_PROXIES": "10.0.0.0/8"}
    environment.pop("RPG_TRACKER_CLIENT_DIR", None)
    with subprocess.Popen(  # noqa: S603 -- the project's own command, with fixed arguments
        [str(command), "--port", str(port)],
        env=environment,
        stderr=subprocess.PIPE,
        text=True,
    ) as server:
        try:
            _wait_for_start(server)
            yield f"http://127.0.0.1:{port}"
        finally:
            server.terminate()
            server.wait(timeout=START_TIMEOUT)


def test_a_forwarding_header_cannot_claim_the_proxys_address(server_url: str) -> None:
    claim = {"Remote-User": "alice", "X-Forwarded-For": "10.0.0.5"}
    with httpx2.Client(base_url=server_url) as http:
        refused = http.get("/api/version", headers=claim)
        health = http.get("/api/health")
    assert refused.status_code == 401
    assert health.status_code == 200
