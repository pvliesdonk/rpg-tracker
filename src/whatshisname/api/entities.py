# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The routes of a campaign's entities."""

from typing import Annotated, Final
from uuid import UUID

from fastapi import APIRouter, HTTPException, Path
from starlette.status import HTTP_404_NOT_FOUND

from whatshisname.api.campaigns import CampaignId, existing_campaign
from whatshisname.api.reads import DatabaseDep, answer
from whatshisname.api.schemas import Answer, Entity
from whatshisname.storage.entities import find_entities, find_entity
from whatshisname.storage.reading import read_notebook

NO_SUCH_ENTITY: Final = "There is no such entity in this campaign"

EntityId = Annotated[UUID, Path()]
"""An entity's identifier, from the address only, as ``CampaignId`` is."""

entities_router = APIRouter(prefix="/entities")
"""The entities; ``campaign_router`` includes it."""


@entities_router.get("")
def read_entities(campaign_id: CampaignId, database: DatabaseDep) -> Answer[list[Entity]]:
    """Give every entity of the campaign, in the order they were added."""
    with read_notebook(database) as reading:
        existing_campaign(reading.connection, campaign_id)
        entities = [
            Entity.model_validate(each) for each in find_entities(reading.connection, campaign_id)
        ]
        return answer(reading.position, entities)


@entities_router.get(
    "/{entity_id}",
    responses={HTTP_404_NOT_FOUND: {"description": "There is no such campaign, or no such entity"}},
)
def read_entity(
    campaign_id: CampaignId, entity_id: EntityId, database: DatabaseDep
) -> Answer[Entity]:
    """Give one entity of the campaign."""
    with read_notebook(database) as reading:
        existing_campaign(reading.connection, campaign_id)
        entity = find_entity(reading.connection, campaign_id, entity_id)
        if entity is None:
            raise HTTPException(HTTP_404_NOT_FOUND, NO_SUCH_ENTITY)
        return answer(reading.position, Entity.model_validate(entity))
