# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The entities of a campaign.

How a request that arrives twice is recognised is in
``docs/design/storage.md``, A request that arrives twice.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from sqlalchemy import select

from whatshisname.storage.changes import RequestAlreadySavedError, record_change
from whatshisname.storage.tables import ENTITY, ENTITY_VERSION, LIST

if TYPE_CHECKING:
    from collections.abc import Sequence

    from sqlalchemy import Connection, RowMapping

    from whatshisname.storage.changes import SentRequest
    from whatshisname.storage.engines import Database


class NoSuchListError(Exception):
    """The campaign has no list with this identifier."""


@dataclass(frozen=True)
class NewEntity:
    """What a user says of an entity they add.

    Attributes:
        campaign_id: The campaign it is in.
        list_id: Its list, one of that campaign's.
        title: What it is called, stored as it is.
        summary: The line that says what it is now, stored as it is; empty
            for none.
    """

    campaign_id: UUID
    list_id: UUID
    title: str
    summary: str


@dataclass(frozen=True)
class AddedEntity:
    """What became of a request to add an entity.

    Attributes:
        entity_id: The entity.
        already_saved: Whether an earlier arrival of the same request added it.
    """

    entity_id: UUID
    already_saved: bool


def add_entity(
    database: Database, new: NewEntity, *, user_id: UUID, request: SentRequest
) -> AddedEntity:
    """Add an entity, once however often the request arrives.

    Args:
        database: The open database.
        new: The entity.
        user_id: The user who adds it. That they may is for the caller to know.
        request: What recognises the request when it arrives again.

    Returns:
        The entity, and whether it was there already.

    Raises:
        NoSuchListError: The campaign has no such list.
        RequestIdReusedError: Another request of the user's with the same
            identifier was saved; ``find_entity_added_by`` finds what it added.
        sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
    """
    entity_id = uuid7()
    try:
        with record_change(
            database, user_id=user_id, campaign_id=new.campaign_id, request=request
        ) as write:
            _check_list(write.connection, new)
            write.add(
                ENTITY,
                {
                    "id": entity_id,
                    "campaign_id": new.campaign_id,
                    "list_id": new.list_id,
                    "title": new.title,
                    "summary": new.summary,
                    "parent_id": None,
                    "deleted": 0,
                },
            )
    except RequestAlreadySavedError as earlier:
        with database.reader.connect() as connection:
            entity = find_entity_added_by(connection, earlier.number)
            return AddedEntity(entity["id"], already_saved=True)
    return AddedEntity(entity_id, already_saved=False)


def _check_list(connection: Connection, new: NewEntity) -> None:
    """Raise when the list is not one of the campaign's.

    The table refuses it too, without saying which of its keys was broken.
    """
    found = connection.scalar(
        select(LIST.c.id).where(LIST.c.campaign_id == new.campaign_id, LIST.c.id == new.list_id)
    )
    if found is None:
        message = "the campaign has no such list"
        raise NoSuchListError(message)


def find_entities(connection: Connection, campaign_id: UUID) -> Sequence[RowMapping]:
    """Find a campaign's entities, in every list.

    Args:
        connection: What to read with.
        campaign_id: The campaign's identifier.

    Returns:
        The entities in the order they were added, which their identifiers have.
    """
    entities = select(ENTITY).where(ENTITY.c.campaign_id == campaign_id)
    return connection.execute(entities.order_by(ENTITY.c.id)).mappings().all()


def find_entity(connection: Connection, campaign_id: UUID, entity_id: UUID) -> RowMapping | None:
    """Find one entity of a campaign.

    Args:
        connection: What to read with.
        campaign_id: The campaign's identifier.
        entity_id: The entity's.

    Returns:
        The entity, or None when the campaign has no such one.
    """
    entity = select(ENTITY).where(ENTITY.c.campaign_id == campaign_id, ENTITY.c.id == entity_id)
    return connection.execute(entity).mappings().one_or_none()


def find_entity_added_by(connection: Connection, change_number: int) -> RowMapping:
    """Find the entity a request added, by the change that was made for it.

    Args:
        connection: What to read with.
        change_number: The number of the change.

    Returns:
        The entity as it is now, in whichever campaign that is.

    Raises:
        sqlalchemy.exc.NoResultFound: The change added no entity.
        sqlalchemy.exc.MultipleResultsFound: It touched several.
    """
    touched = select(ENTITY_VERSION.c.id).where(ENTITY_VERSION.c.change_number == change_number)
    return connection.execute(select(ENTITY).where(ENTITY.c.id.in_(touched))).mappings().one()
