# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The route that finds entities by a title as it is typed (``docs/design/api.md``)."""

from typing import Annotated, Final

from fastapi import APIRouter, Query, Response

from whatshisname.api.campaigns import CampaignId, existing_campaign
from whatshisname.api.entities import with_latest_sessions
from whatshisname.api.reads import DatabaseDep, answer
from whatshisname.api.schemas import Answer, Entity
from whatshisname.domain.matching import best_matches_first
from whatshisname.storage.entities import find_entities
from whatshisname.storage.reading import read_notebook

MOST_MATCHES: Final = 20
"""How many matches one answer has: more than a phone shows; typing on narrows them."""

LONGEST_TYPED: Final = 200
"""How many characters of a title can be asked about, so that the address stays short."""

title_matches_router = APIRouter()
"""The matches; ``campaign_router`` includes it."""


@title_matches_router.get("/title_matches")
def read_title_matches(
    campaign_id: CampaignId,
    database: DatabaseDep,
    response: Response,
    typed: Annotated[
        str,
        Query(
            max_length=LONGEST_TYPED,
            description="What the user typed so far; nothing matches a blank text",
        ),
    ] = "",
) -> Answer[list[Entity]]:
    """Give the entities whose title matches what is typed, of every list, the best first."""
    # What was typed is in the address, which a cache would keep with the answer.
    response.headers["cache-control"] = "no-store"
    with read_notebook(database) as reading:
        campaign = existing_campaign(reading.connection, campaign_id)
        found = best_matches_first(
            find_entities(reading.connection, campaign_id),
            typed,
            title_of=lambda entity: str(entity["title"]),
        )
        return answer(
            reading.position,
            with_latest_sessions(reading.connection, campaign, found[:MOST_MATCHES]),
        )
