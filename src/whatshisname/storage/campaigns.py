# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The campaigns, and the one the notebook makes itself.

What the first campaign starts with, and why, is in
``docs/design/storage.md``, The first campaign.
"""

from typing import TYPE_CHECKING, Final
from uuid import uuid7

from sqlalchemy import select

from whatshisname.storage.changes import record_change
from whatshisname.storage.tables import CAMPAIGN, LIST

if TYPE_CHECKING:
    from whatshisname.storage.engines import Database

_FIRST_LISTS: Final = (
    ("Quests", True),
    ("Places", False),
    ("People & things", False),
    ("Lore & rumours", False),
    ("Loot", True),
)
"""The lists of the first campaign, in their order: the name, and whether it has a checkbox.

Written once. From then on they are the campaign's own, and no other code
knows a list by its name.
"""


class NoCampaignNameError(Exception):
    """There is no campaign yet, and nothing says what to call the first one."""


def make_first_campaign(database: Database, name: str | None) -> None:
    """Make a campaign with its lists when the notebook has none.

    All of it is one change that the notebook itself makes, in the campaign's
    own history: a server killed meanwhile leaves none of it. Where there is a
    campaign already nothing happens, and the name is not looked at.

    Args:
        database: The open database.
        name: What to call the campaign; None when nothing says.

    Raises:
        NoCampaignNameError: There is no campaign, and no name for one.
        sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
    """
    campaign_id = uuid7()
    with record_change(database, user_id=None, campaign_id=campaign_id) as write:
        if write.connection.scalar(select(CAMPAIGN.c.id).limit(1)) is not None:
            return
        if name is None:
            message = "there is no campaign yet, and no name for the first one"
            raise NoCampaignNameError(message)
        write.add(
            CAMPAIGN,
            {"id": campaign_id, "name": name, "archived": 0, "first_session_number": 1},
        )
        for place, (list_name, has_checkbox) in enumerate(_FIRST_LISTS, start=1):
            write.add(
                LIST,
                {
                    "id": uuid7(),
                    "campaign_id": campaign_id,
                    "name": list_name,
                    "place": place,
                    "has_checkbox": int(has_checkbox),
                    "archived": 0,
                },
            )
