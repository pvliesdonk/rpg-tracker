# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The ``rpg-tracker`` command: the one supported way to start the server.

It runs uvicorn with proxy headers off, so the client address the
application sees is the connection's own peer and nothing a request's
``X-Forwarded-For`` can claim. uvicorn's own command line would leave them
on by default, trusting any request from loopback:
``docs/design/reference/uvicorn-proxy-headers.md``.
"""

import argparse
from typing import TYPE_CHECKING

import uvicorn

from rpg_tracker.api.app import create_app

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000


def _parse(argv: Sequence[str] | None) -> argparse.Namespace:
    """Read the command's arguments."""
    parser = argparse.ArgumentParser(prog="rpg-tracker", description="Start the notebook's server.")
    parser.add_argument("--host", default=DEFAULT_HOST, help="address to listen on (%(default)s)")
    parser.add_argument(
        "--port", type=int, default=DEFAULT_PORT, help="port to listen on (%(default)s)"
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, run: Callable[..., None] = uvicorn.run) -> None:
    """Start the server: one uvicorn process, with proxy headers off.

    Args:
        argv: The command's arguments; the process's own when ``None``.
        run: What serves the application; ``uvicorn.run``, replaced in tests.
    """
    arguments = _parse(argv)
    run(create_app(), host=arguments.host, port=arguments.port, proxy_headers=False)
