# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Who is asking: the name the owner's proxy passes, believed only from the proxy.

How the parts behave, and why: ``docs/design/login.md``. What the outside
pieces do: ``docs/design/reference/starlette-authentication.md``,
``uvicorn-proxy-headers.md`` and ``traefik-forward-auth.md``.
"""

from dataclasses import dataclass
from ipaddress import IPv4Address, IPv4Network, IPv6Address, IPv6Network, ip_address, ip_network
from typing import TYPE_CHECKING, Final

# Private, and what Starlette's routing and FastAPI's frontend() match on; the
# same function keeps this check in step with them (docs/design/reference/asgi-root-path.md).
from starlette._utils import get_route_path
from starlette.authentication import AuthCredentials, AuthenticationBackend, SimpleUser
from starlette.datastructures import Headers
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse, Response
from starlette.status import HTTP_303_SEE_OTHER, HTTP_401_UNAUTHORIZED, WS_1008_POLICY_VIOLATION

from rpg_tracker.api.client_files import is_api_path

if TYPE_CHECKING:
    from collections.abc import Mapping

    from fastapi import FastAPI
    from starlette.requests import HTTPConnection
    from starlette.types import ASGIApp, Receive, Scope, Send

TRUSTED_PROXIES_VARIABLE: Final = "RPG_TRACKER_TRUSTED_PROXIES"
"""Names the proxy's address ranges, comma-separated; the server does not start without it."""

USER_HEADER_VARIABLE: Final = "RPG_TRACKER_USER_HEADER"
"""Names the header the proxy puts the person's name in."""

DEFAULT_USER_HEADER: Final = "Remote-User"

DEV_USER_VARIABLE: Final = "RPG_TRACKER_DEV_USER"
"""Names the one person every request is from, for a developer's run without a proxy."""

API_DESCRIPTION_PATH: Final = "/api/openapi.json"
"""Where FastAPI serves the API's description, which the client is generated from."""

API_DOCS_PATH: Final = "/api/docs"
"""Where FastAPI serves the API's interactive page."""

OPEN_PATHS: Final = frozenset({"/api/health", API_DESCRIPTION_PATH, API_DOCS_PATH})
"""The only paths answered without a login: the bare health answer, and the
API's description and its page, which hold no campaign data (#266)."""

NOT_LOGGED_IN: Final = "Not logged in"

_NO_STORE: Final = {"cache-control": "no-store"}
"""Keeps a refusal or a redirect to log in out of every cache."""

_SPACES: Final = " \t"
"""What may surround a name in its header: HTTP's optional whitespace."""


class LoginSettingsError(ValueError):
    """The login's settings are missing or unusable, so the server must not start."""


@dataclass(frozen=True)
class LoginSettings:
    """Where the proxy's requests come from, and which header carries the name.

    Attributes:
        trusted_proxies: The address ranges the proxy connects from.
        user_header: The header the proxy puts the logged-in person's name in.
    """

    trusted_proxies: tuple[IPv4Network | IPv6Network, ...]
    user_header: str


def _parse_range(text: str) -> IPv4Network | IPv6Network:
    """Read one address range, refusing one that would trust every address."""
    try:
        network = ip_network(text, strict=True)
    except ValueError as error:
        message = f"{TRUSTED_PROXIES_VARIABLE}: {text!r} is not an address range ({error})"
        raise LoginSettingsError(message) from error
    if network.prefixlen == 0:
        message = f"{TRUSTED_PROXIES_VARIABLE}: {text!r} would trust every address"
        raise LoginSettingsError(message)
    return network


def load_login_settings(environ: Mapping[str, str]) -> LoginSettings:
    """Read the login's settings from the environment.

    Args:
        environ: The environment, such as ``os.environ``.

    Returns:
        The proxy's address ranges and the name header.

    Raises:
        LoginSettingsError: The ranges are missing, empty, unparsable, have
            host bits set, or include a range that trusts every address.
    """
    parts = [part.strip() for part in environ.get(TRUSTED_PROXIES_VARIABLE, "").split(",")]
    if not any(parts):
        message = f"{TRUSTED_PROXIES_VARIABLE} is not set: name the proxy's address ranges"
        raise LoginSettingsError(message)
    ranges = tuple(_parse_range(part) for part in parts if part)
    header = environ.get(USER_HEADER_VARIABLE, "").strip() or DEFAULT_USER_HEADER
    return LoginSettings(trusted_proxies=ranges, user_header=header)


@dataclass(frozen=True)
class DevLogin:
    """A developer's run without a proxy: every request is from one person.

    Attributes:
        name: The person every request is from.
    """

    name: str


type Login = LoginSettings | DevLogin
"""How the server learns who is asking: from the proxy, or a fixed name."""


def load_dev_login(environ: Mapping[str, str]) -> DevLogin | None:
    """Read a developer's fixed name, the switch for a run without a proxy.

    It cannot be combined with a proxy range. It may serve the client's
    build; the command then still listens on loopback only
    (``rpg_tracker.api.serve.check_listening_address``), which the image,
    listening beyond it, never does.

    Args:
        environ: The environment, such as ``os.environ``.

    Returns:
        The fixed name, stripped, or ``None`` when the setting is unset or blank.

    Raises:
        LoginSettingsError: The name is set beside a proxy range.
    """
    name = environ.get(DEV_USER_VARIABLE, "").strip()
    if not name:
        return None
    if environ.get(TRUSTED_PROXIES_VARIABLE):
        message = (
            f"{DEV_USER_VARIABLE} is for a run without a proxy; "
            f"it cannot be set with {TRUSTED_PROXIES_VARIABLE}"
        )
        raise LoginSettingsError(message)
    return DevLogin(name=name)


def _peer_address(conn: HTTPConnection) -> IPv4Address | IPv6Address | None:
    """The connection's own peer, with an IPv4-mapped IPv6 address as IPv4."""
    if conn.client is None:
        return None
    try:
        address = ip_address(conn.client.host)
    except ValueError:
        return None
    if isinstance(address, IPv6Address) and address.ipv4_mapped is not None:
        return address.ipv4_mapped
    return address


class ProxyHeaderBackend(AuthenticationBackend):
    """Believes the proxy's name header, and only from the proxy's addresses.

    A request from anywhere else, or with no name, two names, a blank one or
    one that is not UTF-8, stays anonymous; ``RequireLogin`` refuses it.
    """

    def __init__(self, settings: LoginSettings) -> None:
        """Keep the settings.

        Args:
            settings: The proxy's address ranges and the name header.
        """
        self.settings = settings

    async def authenticate(self, conn: HTTPConnection) -> tuple[AuthCredentials, SimpleUser] | None:
        """Name the person asking, when the proxy has.

        Args:
            conn: The request or WebSocket being answered.

        Returns:
            The person, or ``None`` when the request did not come from the
            proxy with exactly one non-blank UTF-8 name.
        """
        peer = _peer_address(conn)
        if peer is None or not any(peer in network for network in self.settings.trusted_proxies):
            return None
        name = _one_name(conn, self.settings.user_header)
        if name is None:
            return None
        return AuthCredentials(["authenticated"]), SimpleUser(name)


def _one_name(conn: HTTPConnection, header: str) -> str | None:
    """The header's one value as UTF-8, without surrounding spaces and tabs.

    Read from the raw bytes: Starlette decodes headers as latin-1, which
    turns a UTF-8 name into other characters and lets ``str.strip`` eat a
    trailing byte that latin-1 reads as a space (A0, 85).
    """
    key = header.lower().encode("latin-1")
    values = [value for name, value in conn.scope["headers"] if name == key]
    if len(values) != 1:
        return None
    try:
        name = values[0].decode("utf-8").strip(_SPACES)
    except UnicodeDecodeError:
        return None
    return name or None


class RequireLogin:
    """Refuses every request that ``AuthenticationMiddleware`` left anonymous.

    Under /api the refusal is JSON, elsewhere plain text; both are 401, are
    never kept by a cache and are never a redirect. A WebSocket is closed.
    Paths in ``open_paths`` and non-HTTP scopes (lifespan) pass. With a
    ``login_url``, a browser's navigation outside /api is sent there instead
    of refused.
    """

    def __init__(
        self, app: ASGIApp, open_paths: frozenset[str], login_url: str | None = None
    ) -> None:
        """Wrap the application.

        Args:
            app: The application behind the login.
            open_paths: Paths answered without a login.
            login_url: Where a navigation without a login is sent, when the
                server has a login of its own; ``None`` refuses it.
        """
        self.app = app
        self.open_paths = open_paths
        self.login_url = login_url

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Pass the request on when someone is logged in, or refuse it.

        Args:
            scope: The request's ASGI scope.
            receive: The ASGI receive channel.
            send: The ASGI send channel.
        """
        if scope["type"] not in {"http", "websocket"} or get_route_path(scope) in self.open_paths:
            await self.app(scope, receive, send)
            return
        if scope["user"].is_authenticated:
            await self.app(scope, receive, send)
            return
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": WS_1008_POLICY_VIOLATION})
            return
        if self.login_url is not None and _is_navigation(scope):
            response: Response = RedirectResponse(
                self.login_url, status_code=HTTP_303_SEE_OTHER, headers=_NO_STORE
            )
        else:
            response = _refusal(get_route_path(scope))
        await response(scope, receive, send)


def _is_navigation(scope: Scope) -> bool:
    """Tell whether a request is a browser opening a page outside /api.

    By Fetch Metadata (``Sec-Fetch-Mode: navigate``), or, from a browser that
    sends none, by an ``Accept`` naming HTML. A script's or an asset's request
    is not one, so it never starts a login.
    """
    if scope["type"] != "http" or scope["method"] != "GET" or is_api_path(get_route_path(scope)):
        return False
    headers = Headers(scope=scope)
    mode = headers.get("sec-fetch-mode")
    if mode is not None:
        return mode == "navigate"
    return "text/html" in headers.get("accept", "")


def _refusal(path: str) -> Response:
    """The answer to a request without a login."""
    status, headers = HTTP_401_UNAUTHORIZED, _NO_STORE
    if is_api_path(path):
        return JSONResponse({"detail": NOT_LOGGED_IN}, status_code=status, headers=headers)
    return PlainTextResponse(NOT_LOGGED_IN, status_code=status, headers=headers)


class FixedNameBackend(AuthenticationBackend):
    """Names every request as one person: a developer's ``DevLogin``."""

    def __init__(self, login: DevLogin) -> None:
        """Keep the name.

        Args:
            login: The person every request is from.
        """
        self.login = login

    async def authenticate(
        self,
        conn: HTTPConnection,  # noqa: ARG002 -- the backend interface passes it; the name ignores it
    ) -> tuple[AuthCredentials, SimpleUser]:
        """Name the person asking: always the same one.

        Args:
            conn: The request or WebSocket being answered; unused.

        Returns:
            The fixed person.
        """
        return AuthCredentials(["authenticated"]), SimpleUser(self.login.name)


def add_login(app: FastAPI, login: Login) -> None:
    """Put the login in front of everything the application answers.

    Call it after every other middleware is added, so that the login is the
    outermost layer: authentication first, then the refusal.

    Args:
        app: The application.
        login: The proxy's address ranges and the name header, or a
            developer's fixed name.
    """
    backend: AuthenticationBackend = (
        FixedNameBackend(login) if isinstance(login, DevLogin) else ProxyHeaderBackend(login)
    )
    app.add_middleware(RequireLogin, open_paths=OPEN_PATHS)
    app.add_middleware(AuthenticationMiddleware, backend=backend)
