# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the notebook's own login's settings, read from the environment at start."""

from datetime import timedelta

import pytest

from whatshisname.api.login import LoginSettingsError
from whatshisname.api.login_sessions import LoginSessionTimeouts
from whatshisname.api.oidc import OidcLogin, load_oidc_login

pytestmark = pytest.mark.small

COMPLETE = {
    "WHATSHISNAME_OIDC_ISSUER": "https://login.example.org/",
    "WHATSHISNAME_OIDC_CLIENT_ID": "whatshisname",
    "WHATSHISNAME_OIDC_CLIENT_SECRET": "s3cret",
    "WHATSHISNAME_PUBLIC_URL": "https://dnd.example.org/tracker/",
}


def test_a_complete_login_is_read_with_the_issuer_as_given() -> None:
    # The issuer must equal the ID token's iss to the character, so only the
    # public address loses its trailing slash.
    assert load_oidc_login(COMPLETE) == OidcLogin(
        issuer="https://login.example.org/",
        client_id="whatshisname",
        client_secret="s3cret",  # noqa: S106 -- a test's made-up secret
        public_url="https://dnd.example.org/tracker",
    )


def test_the_redirect_uri_is_built_from_the_public_address() -> None:
    login = load_oidc_login(COMPLETE)

    assert login.redirect_uri == "https://dnd.example.org/tracker/api/login/callback"


def test_the_secret_is_kept_out_of_the_settings_repr() -> None:
    assert "s3cret" not in repr(load_oidc_login(COMPLETE))


def test_the_default_timeouts_are_a_week_idle_and_thirty_days_in_all() -> None:
    login = load_oidc_login(COMPLETE)

    assert login.timeouts == LoginSessionTimeouts(
        idle=timedelta(days=7), absolute=timedelta(days=30)
    )


def test_the_timeouts_can_be_set_in_hours() -> None:
    environ = {
        **COMPLETE,
        "WHATSHISNAME_SESSION_IDLE_HOURS": "12",
        "WHATSHISNAME_SESSION_MAX_HOURS": "48",
    }
    login = load_oidc_login(environ)

    assert login.timeouts == LoginSessionTimeouts(
        idle=timedelta(hours=12), absolute=timedelta(hours=48)
    )


@pytest.mark.parametrize(
    "variable", ["WHATSHISNAME_SESSION_IDLE_HOURS", "WHATSHISNAME_SESSION_MAX_HOURS"]
)
@pytest.mark.parametrize("value", ["0", "-1", "1.5", "a week", "99999999999999"])
def test_a_timeout_that_is_not_whole_positive_hours_stops_the_start(
    variable: str, value: str
) -> None:
    # The two axes are independent: each timeout reads its value the same way.
    with pytest.raises(LoginSettingsError, match=variable):
        load_oidc_login({**COMPLETE, variable: value})


@pytest.mark.parametrize(
    ("variable", "value"),
    [
        ("WHATSHISNAME_OIDC_ISSUER", None),
        ("WHATSHISNAME_OIDC_CLIENT_ID", None),
        ("WHATSHISNAME_OIDC_CLIENT_SECRET", None),
        ("WHATSHISNAME_PUBLIC_URL", None),
        # An address and a plain setting are read by different code.
        ("WHATSHISNAME_OIDC_ISSUER", "  "),
        ("WHATSHISNAME_OIDC_CLIENT_ID", "  "),
    ],
)
def test_a_missing_or_blank_setting_stops_the_start(variable: str, value: str | None) -> None:
    environ = {key: item for key, item in COMPLETE.items() if key != variable}
    if value is not None:
        environ[variable] = value

    with pytest.raises(LoginSettingsError, match=f"{variable} is not set"):
        load_oidc_login(environ)


@pytest.mark.parametrize("variable", ["WHATSHISNAME_OIDC_ISSUER", "WHATSHISNAME_PUBLIC_URL"])
@pytest.mark.parametrize(
    "value",
    [
        "http://example.org",
        "example.org",
        "https://",
        "https://example.org/?a=b",
        "https://example.org/#x",
    ],
    ids=["http", "no-scheme", "no-host", "query", "fragment"],
)
def test_an_address_that_is_not_plain_https_stops_the_start(variable: str, value: str) -> None:
    # The two axes are independent: both addresses are read the same way.
    with pytest.raises(LoginSettingsError, match=f"{variable} must be an https address"):
        load_oidc_login({**COMPLETE, variable: value})
