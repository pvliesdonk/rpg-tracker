# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Who is asking: the name the owner's proxy passes, believed only from the proxy.

How the parts behave, and why: ``docs/design/login.md``. What the outside
pieces do: ``docs/design/reference/starlette-authentication.md``,
``uvicorn-proxy-headers.md`` and ``traefik-forward-auth.md``.
"""

from dataclasses import dataclass
from ipaddress import IPv4Network, IPv6Network, ip_network
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Mapping

TRUSTED_PROXIES_VARIABLE: Final = "RPG_TRACKER_TRUSTED_PROXIES"
"""Names the proxy's address ranges, comma-separated; the server does not start without it."""

USER_HEADER_VARIABLE: Final = "RPG_TRACKER_USER_HEADER"
"""Names the header the proxy puts the person's name in."""

DEFAULT_USER_HEADER: Final = "Remote-User"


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
