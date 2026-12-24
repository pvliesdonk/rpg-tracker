# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""How the server is started: ``serve``, and the ``whatshisname`` command.

The command is the one supported way to run the notebook; ``serve`` starts the
server behind any login it is given. It runs uvicorn with proxy headers off,
so the client address the application sees is the connection's own peer and
nothing a request's ``X-Forwarded-For`` can claim. uvicorn's own command line
would leave them on by default, trusting any request from loopback:
``docs/design/reference/uvicorn-proxy-headers.md``.

Behind a proxy that strips a path prefix, the prefix is passed to uvicorn as
the ASGI root path, the way FastAPI documents it:
``docs/design/reference/asgi-root-path.md``.
"""

import argparse
import ipaddress
import os
from typing import TYPE_CHECKING, Final

import uvicorn

from whatshisname.api.app import create_app
from whatshisname.api.login import (
    DEV_USER_VARIABLE,
    DevLogin,
    LoginSettingsError,
    load_dev_login,
)
from whatshisname.api.oidc import ISSUER_VARIABLE, load_oidc_login

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    from whatshisname.api.login import Login

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000

ROOT_PATH_VARIABLE: Final = "WHATSHISNAME_ROOT_PATH"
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


def is_loopback(host: str) -> bool:
    """Tell whether an address to listen on is reachable from this machine only.

    Args:
        host: The address given to ``--host``: an IP address or a host name.

    Returns:
        Whether it is ``localhost`` or a loopback IP address; any other host
        name is taken as reachable from elsewhere.
    """
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def check_listening_address(login: Login, host: str) -> None:
    """Refuse to serve a developer's fixed name beyond this machine.

    With ``DevLogin`` every request is that user, so anyone who could reach
    the server would be them (threat model, T13).

    Args:
        login: The login the server would run with.
        host: The address it would listen on.

    Raises:
        LoginSettingsError: The login is a developer's fixed name and the
            address is not a loopback one.
    """
    if isinstance(login, DevLogin) and not is_loopback(host):
        message = (
            f"{DEV_USER_VARIABLE} names everyone who reaches the server, so it listens "
            f"on a loopback address only, such as 127.0.0.1; --host is {host!r}"
        )
        raise LoginSettingsError(message)


def load_login(environ: Mapping[str, str]) -> Login:
    """Read the one login the server runs with.

    Args:
        environ: The process's environment.

    Returns:
        The notebook's own login when its issuer is set, else a developer's
        fixed name.

    Raises:
        LoginSettingsError: Neither is set, or the one set is incomplete or
            conflicts with the other.
    """
    login = load_oidc_login(environ) or load_dev_login(environ)
    if login is None:
        message = (
            f"no login is set: set {ISSUER_VARIABLE} and the rest of the notebook's own "
            f"login, or {DEV_USER_VARIABLE} for a developer's run on this machine"
        )
        raise LoginSettingsError(message)
    return login


def _parse(argv: Sequence[str] | None) -> argparse.Namespace:
    """Read the command's arguments."""
    parser = argparse.ArgumentParser(
        prog="whatshisname", description="Start the notebook's server."
    )
    parser.add_argument("--host", default=DEFAULT_HOST, help="address to listen on (%(default)s)")
    parser.add_argument(
        "--port", type=int, default=DEFAULT_PORT, help="port to listen on (%(default)s)"
    )
    return parser.parse_args(argv)


def serve(login: Login, *, host: str, port: int, run: Callable[..., None] = uvicorn.run) -> None:
    """Serve the notebook behind a login: one uvicorn process, until it is stopped.

    Proxy headers and the Server header are off, and the root path is read
    from the environment.

    Args:
        login: How the server learns who is asking.
        host: The address to listen on.
        port: The port to listen on.
        run: What serves the application; ``uvicorn.run``, replaced in tests.

    Raises:
        SystemExit: uvicorn would mangle the root path; the message names the
            setting.
    """
    try:
        root_path = load_root_path(os.environ)
    except RootPathError as error:
        message = f"whatshisname: {error}"
        raise SystemExit(message) from error
    run(
        create_app(login),
        host=host,
        port=port,
        proxy_headers=False,
        server_header=False,
        root_path=root_path,
    )


def main(argv: Sequence[str] | None = None, run: Callable[..., None] = uvicorn.run) -> None:
    """Start the server with the login its settings choose.

    The login's settings are read from the environment first: the notebook's
    own login when its issuer is set, else a developer's fixed name.
    With neither, with an incomplete or conflicting login, with a developer's
    fixed name and an address beyond loopback, or with a root path uvicorn
    would mangle, the server does not start.

    Args:
        argv: The command's arguments; the process's own when ``None``.
        run: What serves the application; ``uvicorn.run``, replaced in tests.

    Raises:
        SystemExit: The login's settings, the address to listen on or the
            root path are missing or unusable; the message names the setting.
    """
    arguments = _parse(argv)
    try:
        login = load_login(os.environ)
        check_listening_address(login, arguments.host)
    except LoginSettingsError as error:
        message = f"whatshisname: {error}"
        raise SystemExit(message) from error
    serve(login, host=arguments.host, port=arguments.port, run=run)
