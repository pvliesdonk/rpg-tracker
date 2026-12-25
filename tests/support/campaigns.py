# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What tests put in a campaign that no route adds yet."""

from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from whatshisname.storage.changes import record_change, wall_clock
from whatshisname.storage.tables import CAMPAIGN, LIST, MEMBER, SESSION

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date, datetime

    from whatshisname.storage.engines import Database


def add_another_campaign(database: Database, *places: int) -> UUID:
    """Add a campaign that has a list at each place, named after it."""
    campaign_id = uuid7()
    with record_change(database, user_id=None, campaign_id=campaign_id) as write:
        write.add(
            CAMPAIGN,
            {"id": campaign_id, "name": "Another", "archived": 1, "first_session_number": 40},
        )
        for place in places:
            write.add(
                LIST,
                {
                    "id": uuid7(),
                    "campaign_id": campaign_id,
                    "name": f"List {place}",
                    "place": place,
                    "has_checkbox": 0,
                    "archived": 1,
                },
            )
    return campaign_id


def add_member(database: Database, campaign_id: UUID, **fields: object) -> str:
    """Add a member, and give their identifier as the API writes it."""
    member_id = uuid7()
    with record_change(database, user_id=None, campaign_id=campaign_id) as write:
        write.add(MEMBER, {"id": member_id, "campaign_id": campaign_id, **fields})
    return str(member_id)


def add_session(
    database: Database,
    campaign_id: UUID,
    *,
    on: date,
    place: int = 1,
    clock: Callable[[], datetime] = wall_clock,
) -> UUID:
    """Add a session without a title, on this date, at this place among those of the date.

    It started when ``clock`` says.
    """
    session_id = uuid7()
    with record_change(database, user_id=None, campaign_id=campaign_id, clock=clock) as write:
        write.add(
            SESSION,
            {
                "id": session_id,
                "campaign_id": campaign_id,
                "date": on,
                "title": None,
                "place": place,
            },
        )
    return session_id
