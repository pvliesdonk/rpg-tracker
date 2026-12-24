# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The members of a campaign, who together are its roster."""

from typing import TYPE_CHECKING

from sqlalchemy import select

from whatshisname.storage.tables import MEMBER

if TYPE_CHECKING:
    from collections.abc import Sequence
    from uuid import UUID

    from sqlalchemy import Connection, RowMapping


def find_member(connection: Connection, campaign_id: UUID, user_id: UUID) -> RowMapping | None:
    """Find the member a user has in a campaign, an archived one too.

    Args:
        connection: What to read with.
        campaign_id: The campaign's identifier.
        user_id: The user's identifier.

    Returns:
        The member, of whom a user has at most one there; None without one.
    """
    member = select(MEMBER).where(MEMBER.c.campaign_id == campaign_id, MEMBER.c.user_id == user_id)
    return connection.execute(member).mappings().one_or_none()


def find_members(connection: Connection, campaign_id: UUID) -> Sequence[RowMapping]:
    """Find a campaign's members, the archived ones too.

    Args:
        connection: What to read with.
        campaign_id: The campaign's identifier.

    Returns:
        The members in the order they were added, which their identifiers have.
    """
    members = select(MEMBER).where(MEMBER.c.campaign_id == campaign_id)
    return connection.execute(members.order_by(MEMBER.c.id)).mappings().all()
