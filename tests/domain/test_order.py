# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the order in which a list shows its entities."""

from uuid import UUID

import pytest

from whatshisname.domain.order import most_recently_changed_first

pytestmark = pytest.mark.small

# As their identifiers tell, added in this order.
STRANGER, MILL, KEY = UUID(int=1), UUID(int=2), UUID(int=3)


def test_the_entity_with_the_latest_change_comes_first() -> None:
    assert most_recently_changed_first({STRANGER: 7, MILL: 12, KEY: 3}) == [MILL, STRANGER, KEY]


def test_of_entities_changed_together_the_one_added_last_comes_first() -> None:
    together = {MILL: 5, KEY: 5, STRANGER: 5}

    assert most_recently_changed_first(together) == [KEY, MILL, STRANGER]
