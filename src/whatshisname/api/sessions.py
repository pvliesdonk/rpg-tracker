# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The route that serves a campaign's sessions (``docs/design/api.md``)."""

from typing import TYPE_CHECKING

from fastapi import APIRouter

from whatshisname.api.campaigns import CampaignId, existing_campaign
from whatshisname.api.reads import DatabaseDep, answer
from whatshisname.api.schemas import Answer, Session
from whatshisname.domain.sessions import asks_from, number_sessions
from whatshisname.storage.reading import read_notebook
from whatshisname.storage.sessions import find_sessions

if TYPE_CHECKING:
    from sqlalchemy import Connection, RowMapping

sessions_router = APIRouter()
"""The sessions; ``campaign_router`` includes it."""


@sessions_router.get("/sessions")
def read_sessions(campaign_id: CampaignId, database: DatabaseDep) -> Answer[list[Session]]:
    """Give the campaign's sessions in their order, the latest last."""
    with read_notebook(database) as reading:
        campaign = existing_campaign(reading.connection, campaign_id)
        return answer(reading.position, sessions_of(reading.connection, campaign))


def sessions_of(connection: Connection, campaign: RowMapping) -> list[Session]:
    """Give a campaign's sessions with what is worked out about each.

    Args:
        connection: What the route reads with.
        campaign: The campaign, as storage has it.

    Returns:
        The sessions in their order, the latest last.
    """
    sessions = find_sessions(connection, campaign["id"])
    numbers = number_sessions(sessions, first=campaign["first_session_number"])
    return [
        Session(
            id=each.id,
            number=numbers[each.id],
            date=each.date,
            title=each.title,
            asks_from=asks_from(each) if each.id == sessions[-1].id else None,
        )
        for each in sessions
    ]
