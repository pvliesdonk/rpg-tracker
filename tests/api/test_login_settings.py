# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the login's settings, read from the environment at start."""

from ipaddress import ip_network

import pytest

from rpg_tracker.api.login import LoginSettingsError, load_login_settings

pytestmark = pytest.mark.small


def test_ranges_and_default_header_are_read() -> None:
    settings = load_login_settings({"RPG_TRACKER_TRUSTED_PROXIES": "10.0.0.0/8, ::1/128"})
    assert settings.trusted_proxies == (ip_network("10.0.0.0/8"), ip_network("::1/128"))
    assert settings.user_header == "Remote-User"


def test_the_header_name_can_be_set() -> None:
    environ = {
        "RPG_TRACKER_TRUSTED_PROXIES": "10.0.0.0/8",
        "RPG_TRACKER_USER_HEADER": "X-Forwarded-User",
    }
    assert load_login_settings(environ).user_header == "X-Forwarded-User"


@pytest.mark.parametrize(
    "value",
    [None, "", "not-an-address", "10.0.0.1/8", "0.0.0.0/0", "::/0"],
    ids=["unset", "empty", "not-an-address", "host-bits-set", "all-of-ipv4", "all-of-ipv6"],
)
def test_a_missing_or_unusable_range_stops_the_start(value: str | None) -> None:
    environ = {} if value is None else {"RPG_TRACKER_TRUSTED_PROXIES": value}
    with pytest.raises(LoginSettingsError, match="RPG_TRACKER_TRUSTED_PROXIES"):
        load_login_settings(environ)
