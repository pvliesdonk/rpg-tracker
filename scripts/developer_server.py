# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Start the server for a developer: no login service, every request from one fixed name.

It is the package's own server behind a login that checks nothing, so it
stays outside the package and the image, and listens on 127.0.0.1 only, with
no option to change that: whoever reaches it is that user
(``docs/design/login.md``, Developer's run).

Usage: ``python -m scripts.developer_server [--port PORT] [--name NAME]``;
`make serve-api` and the browser tests run it.
"""

import argparse
from typing import TYPE_CHECKING, Final

import uvicorn
from starlette.authentication import AuthCredentials, AuthenticationBackend, SimpleUser
from starlette.middleware.authentication import AuthenticationMiddleware

from whatshisname.api.login import OPEN_PATHS, RequireLogin
from whatshisname.api.serve import DEFAULT_PORT, serve

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from fastapi import FastAPI
    from starlette.requests import HTTPConnection

HOST: Final = "127.0.0.1"
"""The one address it listens on, reachable from this machine only."""


class FixedNameLogin(AuthenticationBackend):
    """A login that checks nothing: every request is from the same user."""

    def __init__(self, name: str) -> None:
        """Keep the name.

        Args:
            name: The user every request is from.
        """
        self.name = name

    async def authenticate(
        self,
        conn: HTTPConnection,  # noqa: ARG002 -- the backend interface passes it; the name ignores it
    ) -> tuple[AuthCredentials, SimpleUser]:
        """Name the user asking: always the same one.

        Args:
            conn: The request or WebSocket being answered; unused.

        Returns:
            The fixed user.
        """
        return AuthCredentials(["authenticated"]), SimpleUser(self.name)

    def put_in_front_of(self, app: FastAPI) -> None:
        """Name every request as the one user; there is no logout.

        Args:
            app: The application.
        """
        app.add_middleware(RequireLogin, open_paths=OPEN_PATHS)
        app.add_middleware(AuthenticationMiddleware, backend=self)


def main(argv: Sequence[str] | None = None, run: Callable[..., None] = uvicorn.run) -> None:
    """Start the server on this machine only, with every request from one name.

    Args:
        argv: The script's arguments; the process's own when ``None``.
        run: What serves the application; ``uvicorn.run``, replaced in tests.

    Raises:
        SystemExit: An argument is unknown or unusable, such as a blank name.
    """
    parser = argparse.ArgumentParser(
        prog="python -m scripts.developer_server",
        description=f"Start the notebook's server on {HOST}, without a login service.",
    )
    parser.add_argument(
        "--port", type=int, default=DEFAULT_PORT, help="port to listen on (%(default)s)"
    )
    parser.add_argument("--name", default="dev", help="who every request is from (%(default)s)")
    arguments = parser.parse_args(argv)
    name = arguments.name.strip()
    if not name:
        parser.error("--name must not be blank: it is who every request is from")
    serve(FixedNameLogin(name), host=HOST, port=arguments.port, run=run)


if __name__ == "__main__":
    main()
