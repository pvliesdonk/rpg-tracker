# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The routes of a campaign's history (``docs/design/api.md``, The history)."""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Annotated, Final

from fastapi import APIRouter, Depends, Query
from fastapi.exceptions import RequestValidationError
from starlette.status import HTTP_404_NOT_FOUND, HTTP_410_GONE

from whatshisname.api.campaigns import CampaignId, existing_campaign
from whatshisname.api.entities import EntityId, existing_entity
from whatshisname.api.problems import POSITION_UNKNOWN, ProblemError
from whatshisname.api.reads import DatabaseDep, position_from_text, position_text
from whatshisname.api.schemas import Change, Page, PositionUnknown
from whatshisname.api.schemas import Position as PositionText
from whatshisname.storage.history import Stretch, read_changes
from whatshisname.storage.reading import Position, read_notebook

if TYPE_CHECKING:
    from uuid import UUID

    from whatshisname.storage import history
    from whatshisname.storage.engines import Database

CHANGES_ON_A_PAGE: Final = 50
"""How many changes one answer has: several screens of a phone, read in a few milliseconds."""

# What a cursor begins with, before a position: whether to go on after that or before it.
_ONWARD: Final = "a"
_BACK: Final = "b"

changes_router = APIRouter(
    responses={
        HTTP_410_GONE: {
            "model": PositionUnknown,
            "description": "after or cursor is unknown here, as after a restore",
        }
    }
)
"""The history; ``campaign_router`` includes it."""


@dataclass(frozen=True)
class _Start:
    """Where a page begins: at the latest change without a position."""

    position: Position | None
    onward: bool


async def _start(
    after: Annotated[
        PositionText | None,
        Query(
            description="Give what came after this position, the oldest first; "
            "not together with cursor"
        ),
    ] = None,
    cursor: Annotated[
        PositionText | None,
        Query(description="The next of the page before, to go on with that reading"),
    ] = None,
) -> _Start:
    """Read where the page begins from the request.

    Raises:
        RequestValidationError: Both are given. A cursor already says which
            reading it goes on with, so ``after`` could only contradict it.
        ProblemError: It is no position, or no cursor, the server ever wrote.
    """
    if after is not None and cursor is not None:
        raise RequestValidationError([{"type": "extra_forbidden", "loc": ("query", "after")}])
    if cursor is not None:
        if cursor[0] not in (_ONWARD, _BACK):
            raise _unknown()
        return _Start(_readable(cursor[1:]), onward=cursor[0] == _ONWARD)
    if after is not None:
        return _Start(_readable(after), onward=True)
    return _Start(None, onward=False)


StartDep = Annotated[_Start, Depends(_start)]


@changes_router.get("/changes")
def read_history(campaign_id: CampaignId, start: StartDep, database: DatabaseDep) -> Page[Change]:
    """Give the changes of the campaign, the newest first, or what came after a position."""
    return _read_page(database, start, campaign_id)


@changes_router.get(
    "/entities/{entity_id}/changes",
    responses={HTTP_404_NOT_FOUND: {"description": "There is no such campaign, or no such entity"}},
)
def read_entity_history(
    campaign_id: CampaignId, entity_id: EntityId, start: StartDep, database: DatabaseDep
) -> Page[Change]:
    """Give the changes of one entity and of its entries, as the campaign's history has them."""
    return _read_page(database, start, campaign_id, entity_id)


def _read_page(
    database: Database, start: _Start, campaign_id: UUID, entity_id: UUID | None = None
) -> Page[Change]:
    """Read one page of a history, with what to ask for the next one with."""
    with read_notebook(database) as reading:
        existing_campaign(reading.connection, campaign_id)
        if entity_id is not None:
            existing_entity(reading.connection, campaign_id, entity_id)
        if start.position is not None and not reading.position.knows(start.position):
            raise _unknown()
        number = None if start.position is None else start.position.number
        changes, more = read_changes(
            reading.connection,
            Stretch(campaign_id, number, start.onward, entity_id),
            at_most=CHANGES_ON_A_PAGE,
        )
        generation = reading.position.generation
        shown = [_shown(change, generation) for change in changes]
        way = _ONWARD if start.onward else _BACK
        return Page(
            position=position_text(reading.position),
            data=shown,
            next=way + shown[-1].position if more else None,
        )


def _shown(change: history.Change, generation: bytes) -> Change:
    """Write a change in the one shape the API has for it."""
    return Change.model_validate(
        {
            "position": position_text(Position(generation, change.number)),
            "moment": change.moment,
            "made_by": change.user_id and {"user_id": change.user_id, "name": change.member_name},
            "things": [
                {
                    "kind": version.kind,
                    "id": version.thing_id,
                    "removed": version.removed,
                    "changed": version.changed,
                    "value": version.fields,
                }
                for version in change.versions
            ],
        }
    )


def _readable(text: str) -> Position:
    """Read a position back, or answer the request with a 410."""
    position = position_from_text(text)
    if position is None:
        raise _unknown()
    return position


def _unknown() -> ProblemError:
    """Refuse a position nobody can tell what came after or before."""
    return ProblemError(
        PositionUnknown(
            type=POSITION_UNKNOWN,
            title="The position is not known here; read afresh",
            status=HTTP_410_GONE,
        )
    )
