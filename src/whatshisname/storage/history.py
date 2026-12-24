# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the versions of a thing say about the changes that made them."""

from itertools import pairwise
from typing import TYPE_CHECKING

from sqlalchemy import func, select

if TYPE_CHECKING:
    from uuid import UUID

    from sqlalchemy import Connection, Table


def fields_changed_since(
    connection: Connection, versions: Table, thing_id: UUID, number: int
) -> frozenset[str]:
    """Tell which fields of a thing any change after a given one changed.

    A field that was changed and changed back is among them.

    Args:
        connection: What to read with.
        versions: The versions table of the thing's kind.
        thing_id: The thing's identifier.
        number: The number of the change, which need not have touched the thing.

    Returns:
        The names of the fields; every one when the thing was not there yet.
    """
    of_the_thing = versions.c.id == thing_id
    # The thing as it was at that change is its last version up to there.
    seen = (
        select(func.max(versions.c.change_number))
        .where(of_the_thing, versions.c.change_number <= number)
        .scalar_subquery()
    )
    statement = (
        select(versions)
        .where(of_the_thing, versions.c.change_number >= func.coalesce(seen, 0))
        .order_by(versions.c.change_number)
    )
    since = connection.execute(statement).mappings().all()
    names = frozenset(versions.c.keys()) - {"change_number"}
    if not since or since[0]["change_number"] > number:
        return names
    return frozenset(
        name for before, after in pairwise(since) for name in names if after[name] != before[name]
    )
