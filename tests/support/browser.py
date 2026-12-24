# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""A browser that logs in at the notebook, played by the test.

It follows the notebook's redirect to the provider by hand
(``FakeOidcProvider.authorize``), then comes back to the callback with the
code, carrying the cookies the notebook set.
"""

from typing import TYPE_CHECKING, Final
from urllib.parse import parse_qsl, urlsplit

from tests.fakes.oidc_provider import CLIENT_ID, CLIENT_SECRET, ISSUER, FakeOidcProvider
from whatshisname.api.oidc import CALLBACK_PATH, LOGIN_PATH, OidcLogin

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    import httpx2

    from tests.fakes.clock import FakeClock

PUBLIC_URL: Final = "https://dnd.example.org"
NAVIGATION: Final = {"sec-fetch-mode": "navigate", "accept": "text/html"}


class Browser:
    """A browser at the notebook, with the provider it logs in at."""

    def __init__(self, http: httpx2.AsyncClient, provider: FakeOidcProvider) -> None:
        """Keep the client the browser asks through, and the provider."""
        self.http = http
        self.provider = provider

    async def start(self) -> httpx2.Response:
        """Open the login, as a navigation."""
        return await self.http.get(LOGIN_PATH, headers=NAVIGATION)

    async def come_back(self, start: httpx2.Response, **change: str) -> httpx2.Response:
        """Log in at the provider and follow its redirect back to the callback.

        Args:
            start: The notebook's redirect to the provider.
            change: Query parameters of the redirect back to change.
        """
        location = urlsplit(start.headers["location"])
        assert f"{location.scheme}://{location.netloc}{location.path}" == (
            f"{ISSUER}/api/oidc/authorization"
        )
        query = dict(parse_qsl(location.query))
        assert query["redirect_uri"] == PUBLIC_URL + CALLBACK_PATH
        back = {"code": self.provider.authorize(query), "state": query["state"], **change}
        return await self.http.get(CALLBACK_PATH, params=back, headers=NAVIGATION)

    async def log_in(self) -> httpx2.Response:
        """The whole login."""
        return await self.come_back(await self.start())


def oidc_login(
    provider: FakeOidcProvider, clock: FakeClock, login_session_clock: Callable[[], datetime]
) -> OidcLogin:
    """The notebook's own login, at ``PUBLIC_URL``, with the fake provider as its login service."""
    return OidcLogin(
        issuer=ISSUER,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        public_url=PUBLIC_URL,
        transport=provider.transport,
        clock=clock,
        login_session_clock=login_session_clock,
    )
