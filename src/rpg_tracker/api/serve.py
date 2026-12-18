# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The ``rpg-tracker`` command: the one supported way to start the server.

It runs uvicorn with proxy headers off, so the client address the
application sees is the connection's own peer and nothing a request's
``X-Forwarded-For`` can claim. uvicorn's own command line would leave them
on by default, trusting any request from loopback:
``docs/design/reference/uvicorn-proxy-headers.md``.

Behind a proxy that strips a path prefix, the prefix is passed to uvicorn as
the ASGI root path, the way FastAPI documents it:
``docs/design/reference/asgi-root-path.md``.
"""

import argparse
import os
from typing import TYPE_CHECKING, Final

import uvicorn

from rpg_tracker.api.app import create_app
from rpg_tracker.api.login import LoginSettingsError, load_dev_login, load_login_settings

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000

ROOT_PATH_VARIABLE: Final = "RPG_TRACKER_ROOT_PATH"
"""Names the path prefix the proxy strips, such as ``/tracker``; unset when there is none."""


class RootPathError(ValueError):
    """The root path is one uvicorn would put in front of every path wrongly."""


def load_root_path(environ: Mapping[str, str]) -> str:
    """Read the path prefix the proxy strips, to pass to uvicorn as the root path.

    uvicorn puts the value in front of every request's path as given, so it
    must start with a slash and must not end with one.

    Args:
        environ: The process's environment.

    Returns:
        The prefix, or an empty string when the setting is unset or empty.

    Raises:
        RootPathError: The setting does not start with a slash, or ends with one.
    """
    root_path = environ.get(ROOT_PATH_VARIABLE, "")
    if root_path and (not root_path.startswith("/") or root_path.endswith("/")):
        message = (
            f"{ROOT_PATH_VARIABLE} must start with / and not end with one, "
            f"such as /tracker, or be unset; it is {root_path!r}"
        )
        raise RootPathError(message)
    return root_path


def _parse(argv: Sequence[str] | None) -> argparse.Namespace:
    """Read the command's arguments."""
    parser = argparse.ArgumentParser(prog="rpg-tracker", description="Start the notebook's server.")
    parser.add_argument("--host", default=DEFAULT_HOST, help="address to listen on (%(default)s)")
    parser.add_argument(
        "--port", type=int, default=DEFAULT_PORT, help="port to listen on (%(default)s)"
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, run: Callable[..., None] = uvicorn.run) -> None:
    """Start the server: one uvicorn process, with proxy headers and the Server header off.

    The login's settings and the root path are read from the environment
    first; without the proxy's address ranges, or with a root path uvicorn
    would mangle, the server does not start.

    Args:
        argv: The command's arguments; the process's own when ``None``.
        run: What serves the application; ``uvicorn.run``, replaced in tests.

    Raises:
        SystemExit: The login's settings or the root path are missing or
            unusable; the message names the setting.
    """
    arguments = _parse(argv)
    try:
        login = load_dev_login(os.environ) or load_login_settings(os.environ)
        root_path = load_root_path(os.environ)
    except (LoginSettingsError, RootPathError) as error:
        message = f"rpg-tracker: {error}"
        raise SystemExit(message) from error
    run(
        create_app(login),
        host=arguments.host,
        port=arguments.port,
        proxy_headers=False,
        server_header=False,
        root_path=root_path,
    )
