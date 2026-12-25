# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The entries of an entity's journal.

What adding text does when others add too is in ``docs/design/storage.md``,
Adding text to an entry.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from sqlalchemy import select

from whatshisname.domain.entries import with_text_added
from whatshisname.storage.changes import RequestAlreadySavedError, record_change
from whatshisname.storage.entities import NoSuchEntityError, find_entity
from whatshisname.storage.tables import ENTRY, ENTRY_VERSION, SESSION

if TYPE_CHECKING:
    from sqlalchemy import Connection, RowMapping

    from whatshisname.storage.changes import SentRequest, Write
    from whatshisname.storage.engines import Database


class NoSuchSessionError(Exception):
    """The campaign has no session with this identifier."""


@dataclass(frozen=True)
class TextToAdd:
    """What a user writes about an entity for a session.

    Attributes:
        campaign_id: The campaign of both.
        entity_id: The entity whose journal it goes in.
        session_id: The session whose entry it goes in.
        text: The text, stored as it is.
    """

    campaign_id: UUID
    entity_id: UUID
    session_id: UUID
    text: str


@dataclass(frozen=True)
class AddedText:
    """What became of a request to add text.

    Attributes:
        entry_id: The entry the text is in.
        already_saved: Whether an earlier arrival of the same request added it.
    """

    entry_id: UUID
    already_saved: bool


def add_text(
    database: Database, addition: TextToAdd, *, user_id: UUID, request: SentRequest
) -> AddedText:
    """Add text to an entity's entry for a session, once however often the request arrives.

    Args:
        database: The open database.
        addition: The text, and where it goes.
        user_id: The user who adds it. That they may is for the caller to know.
        request: What recognises the request when it arrives again.

    Returns:
        The entry, and whether the text was in it already.

    Raises:
        whatshisname.storage.entities.NoSuchEntityError: The campaign has no
            such entity.
        NoSuchSessionError: The campaign has no such session.
        whatshisname.domain.entries.BlankTextError: There is no text in it.
            Only looked at once the entity and the session are there.
        RequestIdReusedError: Another request of the user's with the same
            identifier was saved; ``find_entry_written_by`` finds the entry
            when that one added text.
        sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
    """
    try:
        with record_change(
            database, user_id=user_id, campaign_id=addition.campaign_id, request=request
        ) as write:
            entry_id = add_text_within(write, addition)
    except RequestAlreadySavedError as earlier:
        with database.reader.connect() as connection:
            entry = find_entry_written_by(connection, earlier.number)
            return AddedText(entry["id"], already_saved=True)
    return AddedText(entry_id, already_saved=False)


def add_text_within(write: Write, addition: TextToAdd) -> UUID:
    """Add text as part of a change that does more, such as starting its session.

    What the entry holds is read in the write's database transaction, so no
    other addition comes between, and the entity and the session may be ones
    this write added.

    Args:
        write: The write, in the history of the addition's campaign.
        addition: The text, and where it goes.

    Returns:
        The entry: the journal's one for that session, made when there was none.

    Raises:
        whatshisname.storage.entities.NoSuchEntityError: The campaign has no
            such entity.
        NoSuchSessionError: The campaign has no such session.
        whatshisname.domain.entries.BlankTextError: There is no text in it.
            Only looked at once the entity and the session are there.
        sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
    """
    _check_place(write.connection, addition)
    entry = _find_entry_for(write.connection, addition)
    text = with_text_added("" if entry is None else entry["text"], addition.text)
    if entry is not None:
        entry_id: UUID = entry["id"]
        write.change(ENTRY, {"id": entry_id, "text": text})
        return entry_id
    entry_id = uuid7()
    write.add(
        ENTRY,
        {
            "id": entry_id,
            "campaign_id": addition.campaign_id,
            "entity_id": addition.entity_id,
            "session_id": addition.session_id,
            "text": text,
        },
    )
    return entry_id


def _check_place(connection: Connection, addition: TextToAdd) -> None:
    """Raise when the entity or the session is not one of the campaign's.

    The table refuses it too, without saying which of its keys was broken.
    """
    campaign_id = addition.campaign_id
    if find_entity(connection, campaign_id, addition.entity_id) is None:
        message = "the campaign has no such entity"
        raise NoSuchEntityError(message)
    session = select(SESSION.c.id).where(
        SESSION.c.campaign_id == campaign_id, SESSION.c.id == addition.session_id
    )
    if connection.scalar(session) is None:
        message = "the campaign has no such session"
        raise NoSuchSessionError(message)


def _find_entry_for(connection: Connection, addition: TextToAdd) -> RowMapping | None:
    """Find the entry the text goes in; None when it is still to be made."""
    entry = select(ENTRY).where(
        ENTRY.c.entity_id == addition.entity_id, ENTRY.c.session_id == addition.session_id
    )
    return connection.execute(entry).mappings().one_or_none()


def find_entry_written_by(connection: Connection, change_number: int) -> RowMapping:
    """Find the entry a request added text to, by the change that was made for it.

    Args:
        connection: What to read with.
        change_number: The number of the change.

    Returns:
        The entry as it is now, in whichever campaign that is.

    Raises:
        sqlalchemy.exc.NoResultFound: The change wrote no entry.
        sqlalchemy.exc.MultipleResultsFound: It wrote several.
    """
    touched = select(ENTRY_VERSION.c.id).where(ENTRY_VERSION.c.change_number == change_number)
    return connection.execute(select(ENTRY).where(ENTRY.c.id.in_(touched))).mappings().one()
