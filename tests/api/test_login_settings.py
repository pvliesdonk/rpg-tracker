# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the login's settings, read from the environment at start."""

from ipaddress import ip_network

import pytest

from rpg_tracker.api.login import DevLogin, LoginSettingsError, load_dev_login, load_login_settings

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


def test_a_dev_name_switches_to_the_fixed_name_without_a_proxy_range() -> None:
    assert load_dev_login({"RPG_TRACKER_DEV_USER": " dev "}) == DevLogin(name="dev")


@pytest.mark.parametrize("value", [None, "", "  "], ids=["unset", "empty", "blank"])
def test_without_a_dev_name_the_proxy_login_applies(value: str | None) -> None:
    environ = {} if value is None else {"RPG_TRACKER_DEV_USER": value}
    assert load_dev_login(environ) is None


def test_a_dev_name_beside_a_proxy_range_stops_the_start() -> None:
    # Which login applies would be unclear.
    environ = {"RPG_TRACKER_DEV_USER": "dev", "RPG_TRACKER_TRUSTED_PROXIES": "10.0.0.0/8"}
    with pytest.raises(LoginSettingsError, match=r"DEV_USER.*TRUSTED_PROXIES"):
        load_dev_login(environ)


def test_a_dev_name_may_serve_the_client_build() -> None:
    # The browser tests serve the build as the image does, on loopback; the
    # image itself listens beyond loopback, which still refuses the name
    # (rpg_tracker.api.serve.check_listening_address).
    environ = {"RPG_TRACKER_DEV_USER": "dev", "RPG_TRACKER_CLIENT_DIR": "client/build"}
    assert load_dev_login(environ) == DevLogin(name="dev")
