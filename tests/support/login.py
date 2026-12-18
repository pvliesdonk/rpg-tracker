# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login settings tests build the application with, and the proxy's header.

In-process requests come from 127.0.0.1 (httpx2's ``ASGITransport``
default), so trusting that address and sending the name header makes a test
request look like one the owner's proxy passed on.
"""

from ipaddress import ip_network
from typing import Final

from rpg_tracker.api.login import LoginSettings

AS_LOCAL_PROXY: Final = LoginSettings(
    trusted_proxies=(ip_network("127.0.0.1/32"),), user_header="Remote-User"
)
"""Trusts the address in-process requests come from."""

LOGGED_IN: Final = {"Remote-User": "alice"}
"""The header the proxy would add for a person called alice."""
