# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The campaigns, and the router everything in a campaign hangs on."""

from typing import TYPE_CHECKING, Annotated, Final
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, Request
from starlette.status import HTTP_403_FORBIDDEN, HTTP_404_NOT_FOUND

from whatshisname.api.forgery import SAFE_METHODS
from whatshisname.api.problems import NOT_A_MEMBER, ProblemError
from whatshisname.api.reads import DatabaseDep, answer
from whatshisname.api.schemas import Answer, Campaign, List, Member, NotAMember
from whatshisname.domain.sessions import next_session_number
from whatshisname.storage.campaigns import find_campaign, find_campaigns, find_lists
from whatshisname.storage.members import find_member, find_members
from whatshisname.storage.reading import read_notebook
from whatshisname.storage.sessions import find_sessions

if TYPE_CHECKING:
    from sqlalchemy import Connection, RowMapping

NO_SUCH_CAMPAIGN: Final = "There is no such campaign"

CAMPAIGN_PATH: Final = "/campaigns/{campaign_id}"
"""The address of a campaign, with everything in it below."""

CampaignId = Annotated[UUID, Path()]
"""A campaign's identifier, from the address only.

Without ``Path``, FastAPI would take it from the query on a route whose address
lacks it, and the caller would choose which campaign is checked
(``docs/design/reference/fastapi-shared-checks.md``, A check that reads a path
parameter).
"""


def require_member(request: Request, campaign_id: CampaignId, database: DatabaseDep) -> None:
    """Let a request that may change something through only from a member of the campaign.

    An archived member is no longer in use, so it lets nobody write. Reading
    needs no member.

    Args:
        request: The request, from a user who is logged in.
        campaign_id: The campaign in the address.
        database: The open database.

    Raises:
        HTTPException: There is no such campaign.
        ProblemError: The user has no member there, or an archived one.
    """
    if request.method in SAFE_METHODS:
        return
    with read_notebook(database) as reading:
        existing_campaign(reading.connection, campaign_id)
        member = find_member(reading.connection, campaign_id, request.user.user_id)
    if member is None or member["archived"]:
        raise ProblemError(
            NotAMember(
                type=NOT_A_MEMBER,
                title="Only a member of the campaign can change something in it",
                status=HTTP_403_FORBIDDEN,
            )
        )


campaigns_router = APIRouter(prefix="/campaigns")
"""The campaigns themselves."""

campaign_router = APIRouter(
    prefix=CAMPAIGN_PATH,
    dependencies=[Depends(require_member)],
    responses={HTTP_404_NOT_FOUND: {"description": NO_SUCH_CAMPAIGN}},
)
"""Every route in a campaign, one campaign itself included: only a member writes there."""


@campaigns_router.get("")
def read_campaigns(database: DatabaseDep) -> Answer[list[Campaign]]:
    """Give every campaign, the oldest first."""
    with read_notebook(database) as reading:
        campaigns = [
            _with_next_session_number(reading.connection, campaign)
            for campaign in find_campaigns(reading.connection)
        ]
        return answer(reading.position, campaigns)


@campaign_router.get("")
def read_campaign(campaign_id: CampaignId, database: DatabaseDep) -> Answer[Campaign]:
    """Give one campaign."""
    with read_notebook(database) as reading:
        campaign = existing_campaign(reading.connection, campaign_id)
        return answer(reading.position, _with_next_session_number(reading.connection, campaign))


@campaign_router.get("/lists")
def read_lists(campaign_id: CampaignId, database: DatabaseDep) -> Answer[list[List]]:
    """Give the campaign's lists in their order, the archived ones too."""
    with read_notebook(database) as reading:
        existing_campaign(reading.connection, campaign_id)
        lists = [List.model_validate(each) for each in find_lists(reading.connection, campaign_id)]
        return answer(reading.position, lists)


@campaign_router.get("/members")
def read_members(campaign_id: CampaignId, database: DatabaseDep) -> Answer[list[Member]]:
    """Give the campaign's members in the order they were added, the archived ones too."""
    with read_notebook(database) as reading:
        existing_campaign(reading.connection, campaign_id)
        members = [
            Member.model_validate(each) for each in find_members(reading.connection, campaign_id)
        ]
        return answer(reading.position, members)


def _with_next_session_number(connection: Connection, campaign: RowMapping) -> Campaign:
    """Give a campaign, as storage has it, with the number a session started now gets."""
    sessions = find_sessions(connection, campaign["id"])
    number = next_session_number(sessions, first=campaign["first_session_number"])
    return Campaign.model_validate({**campaign, "next_session_number": number})


def existing_campaign(connection: Connection, campaign_id: UUID) -> RowMapping:
    """Find a campaign, or answer the request with a 404.

    Args:
        connection: What the route reads with.
        campaign_id: The campaign in the address.

    Returns:
        The campaign, as storage has it.

    Raises:
        HTTPException: There is no such campaign.
    """
    campaign = find_campaign(connection, campaign_id)
    if campaign is None:
        raise HTTPException(HTTP_404_NOT_FOUND, NO_SUCH_CAMPAIGN)
    return campaign
