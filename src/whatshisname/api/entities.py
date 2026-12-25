# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The routes of a campaign's entities."""

from typing import TYPE_CHECKING, Annotated, Final
from uuid import UUID

from fastapi import APIRouter, HTTPException, Path, Request, Response
from starlette.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
    HTTP_503_SERVICE_UNAVAILABLE,
)

from whatshisname.api.campaigns import CampaignId, existing_campaign
from whatshisname.api.problems import CHANGED_SINCE, REQUEST_ID_REUSED, ProblemError
from whatshisname.api.reads import DatabaseDep, answer, position_from_text, position_text
from whatshisname.api.schemas import (
    Answer,
    ChangedSince,
    Entity,
    EntityToAdd,
    EntityToCorrect,
    RefusedEntityFields,
    RequestIdReused,
)
from whatshisname.api.writes import CANNOT_SAVE, saving, sent_request
from whatshisname.storage.changes import RequestIdReusedError
from whatshisname.storage.entities import (
    CORRECTABLE,
    ChangedSinceError,
    EntityCorrection,
    NewEntity,
    NoSuchEntityError,
    NoSuchListError,
    find_entities,
    find_entity,
    find_entity_added_by,
)
from whatshisname.storage.entities import add_entity as save_entity
from whatshisname.storage.entities import correct_entity as save_correction
from whatshisname.storage.reading import read_notebook

if TYPE_CHECKING:
    from sqlalchemy import Connection, RowMapping

    from whatshisname.storage.engines import Database
    from whatshisname.storage.entities import Correctable

NO_SUCH_ENTITY: Final = "There is no such entity in this campaign"

NO_SUCH_LIST: Final = "There is no such list in this campaign"

EntityId = Annotated[UUID, Path()]
"""An entity's identifier, from the address only, as ``CampaignId`` is."""

entities_router = APIRouter(prefix="/entities")
"""The entities; ``campaign_router`` includes it."""


@entities_router.get("")
def read_entities(campaign_id: CampaignId, database: DatabaseDep) -> Answer[list[Entity]]:
    """Give every entity of the campaign, whatever its list, the most recently changed first."""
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
        entity = existing_entity(reading.connection, campaign_id, entity_id)
        return answer(reading.position, Entity.model_validate(entity))


@entities_router.post(
    "",
    status_code=HTTP_201_CREATED,
    responses={
        HTTP_200_OK: {
            "model": Answer[Entity],
            "description": "The same request added it before; this is the entity as it is now",
        },
        HTTP_404_NOT_FOUND: {"description": "There is no such campaign, or no such list"},
        HTTP_409_CONFLICT: {
            "model": RequestIdReused[Entity],
            "description": "Another request with this request_id added an entity before",
        },
        HTTP_503_SERVICE_UNAVAILABLE: {"description": CANNOT_SAVE},
    },
)
def add_entity(
    campaign_id: CampaignId,
    new: EntityToAdd,
    request: Request,
    response: Response,
    database: DatabaseDep,
) -> Answer[Entity]:
    """Add an entity to a list of the campaign, once however often the request arrives."""
    try:
        with saving():
            added = save_entity(
                database,
                NewEntity(campaign_id, new.list_id, new.title, new.summary),
                user_id=request.user.user_id,
                request=sent_request(f"/campaigns/{campaign_id}/entities", new),
            )
    except NoSuchListError as error:
        raise HTTPException(HTTP_404_NOT_FOUND, NO_SUCH_LIST) from error
    except RequestIdReusedError as earlier:
        raise _refusal_of_another(database, earlier) from earlier
    if added.already_saved:
        response.status_code = HTTP_200_OK
    with read_notebook(database) as reading:
        entity = existing_entity(reading.connection, campaign_id, added.entity_id)
        return answer(reading.position, Entity.model_validate(entity))


@entities_router.patch(
    "/{entity_id}",
    responses={
        HTTP_404_NOT_FOUND: {"description": "There is no such campaign, or no such entity"},
        HTTP_409_CONFLICT: {
            "model": ChangedSince[RefusedEntityFields],
            "description": "A field to correct was changed after based_on; nothing is saved",
        },
        HTTP_503_SERVICE_UNAVAILABLE: {"description": CANNOT_SAVE},
    },
)
def correct_entity(
    campaign_id: CampaignId,
    entity_id: EntityId,
    correction: EntityToCorrect,
    request: Request,
    database: DatabaseDep,
) -> Answer[Entity]:
    """Correct an entity's title or summary, unless someone else did since the user read it."""
    fields: dict[Correctable, str] = {
        name: getattr(correction, name)
        for name in CORRECTABLE
        if name in correction.model_fields_set
    }
    based_on = position_from_text(correction.based_on)
    try:
        with saving():
            save_correction(
                database,
                EntityCorrection(campaign_id, entity_id, fields, based_on),
                user_id=request.user.user_id,
            )
    except NoSuchEntityError as error:
        raise HTTPException(HTTP_404_NOT_FOUND, NO_SUCH_ENTITY) from error
    except ChangedSinceError as changed:
        raise _refusal_to_overwrite(changed) from changed
    with read_notebook(database) as reading:
        entity = existing_entity(reading.connection, campaign_id, entity_id)
        return answer(reading.position, Entity.model_validate(entity))


def existing_entity(connection: Connection, campaign_id: UUID, entity_id: UUID) -> RowMapping:
    """Find an entity of the campaign, or answer the request with a 404.

    Args:
        connection: What the route reads with.
        campaign_id: The campaign in the address.
        entity_id: The entity in the address.

    Returns:
        The entity, as storage has it.

    Raises:
        HTTPException: The campaign has no such entity.
    """
    entity = find_entity(connection, campaign_id, entity_id)
    if entity is None:
        raise HTTPException(HTTP_404_NOT_FOUND, NO_SUCH_ENTITY)
    return entity


def _refusal_of_another(database: Database, earlier: RequestIdReusedError) -> ProblemError:
    """Refuse a request with the identifier of another, and show what that one added."""
    with read_notebook(database) as reading:
        entity = find_entity_added_by(reading.connection, earlier.number)
        return ProblemError(
            RequestIdReused[Entity](
                type=REQUEST_ID_REUSED,
                title="Another request with this request_id was saved before",
                status=HTTP_409_CONFLICT,
                position=position_text(reading.position),
                data=Entity.model_validate(entity),
            )
        )


def _refusal_to_overwrite(changed: ChangedSinceError) -> ProblemError:
    """Refuse a correction, and show what it would have overwritten."""
    return ProblemError(
        ChangedSince[RefusedEntityFields](
            type=CHANGED_SINCE,
            title="What the correction would overwrite was changed after based_on",
            status=HTTP_409_CONFLICT,
            position=position_text(changed.position),
            data=RefusedEntityFields.model_validate(changed.present),
        )
    )
