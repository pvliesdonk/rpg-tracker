# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login tests build the application with when the login is not what they test."""

from typing import Final

from tests.fakes.oidc_provider import CLIENT_ID, CLIENT_SECRET, ISSUER
from whatshisname.api.login import DevLogin
from whatshisname.api.oidc import OidcLogin

AS_DEVELOPER: Final = DevLogin(name="alice")
"""Every request is from alice, as in a developer's run."""

NOTEBOOK_URL: Final = "https://notebook.example.org"
"""Where the notebook of ``WITHOUT_A_LOGIN_SESSION`` is reached."""

WITHOUT_A_LOGIN_SESSION: Final = OidcLogin(
    issuer=ISSUER, client_id=CLIENT_ID, client_secret=CLIENT_SECRET, public_url=NOTEBOOK_URL
)
"""The notebook's own login, for requests that carry no login session.

Nothing reaches the login service until someone logs in, so a test that
logs nobody in needs no fake of it.
"""
