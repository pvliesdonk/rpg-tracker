# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login tests build the application with when the login is not what they test."""

from typing import Final

from rpg_tracker.api.login import DevLogin

AS_DEVELOPER: Final = DevLogin(name="alice")
"""Every request is from alice, as in a developer's run."""
