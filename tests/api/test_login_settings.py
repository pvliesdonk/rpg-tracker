# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of a developer's fixed name, read from the environment at start."""

import pytest

from whatshisname.api.login import DevLogin, load_dev_login

pytestmark = pytest.mark.small


def test_a_dev_name_switches_to_the_fixed_name() -> None:
    assert load_dev_login({"WHATSHISNAME_DEV_USER": " dev "}) == DevLogin(name="dev")


@pytest.mark.parametrize("value", [None, "", "  "], ids=["unset", "empty", "blank"])
def test_without_a_dev_name_there_is_no_fixed_name(value: str | None) -> None:
    environ = {} if value is None else {"WHATSHISNAME_DEV_USER": value}
    assert load_dev_login(environ) is None


def test_a_dev_name_may_serve_the_client_build() -> None:
    # The browser tests serve the build as the image does, on loopback; the
    # image itself listens beyond loopback, which still refuses the name
    # (whatshisname.api.serve.check_listening_address).
    environ = {"WHATSHISNAME_DEV_USER": "dev", "WHATSHISNAME_CLIENT_DIR": "client/build"}
    assert load_dev_login(environ) == DevLogin(name="dev")
