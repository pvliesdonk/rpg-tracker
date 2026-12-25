# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the tests of storage share."""

from typing import TYPE_CHECKING

import pytest

from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from uuid import UUID

    from whatshisname.storage.engines import Database


@pytest.fixture
def anna(database: Database) -> UUID:
    """A user."""
    return find_or_add_user(database, issuer="https://login.example.org", subject="a")
