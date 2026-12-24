# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The order in which a list shows its entities."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping
    from uuid import UUID


def most_recently_changed_first(last_changes: Mapping[UUID, int]) -> list[UUID]:
    """Put entities in the order of every list, the most recently changed first.

    Changes are compared by their place in the order of the history, since
    their moments go back when the clock is set back. Of entities that one
    change touched last, the one added last comes first, which their
    identifiers tell.

    Args:
        last_changes: The number of the last change of each entity, by the
            entity's identifier.

    Returns:
        The identifiers, in order.
    """
    return sorted(last_changes, key=lambda each: (last_changes[each], each), reverse=True)
