# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The entries of an entity's journal.

What adding text does when others add too is in ``docs/design/storage.md``,
Adding text to an entry; how a journal is read, in Reading a journal there, and
which session each journal comes to, in The latest session of each entity.
"""

from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from sqlalchemy import select

from whatshisname.domain.entries import with_text_added, writers
from whatshisname.storage.changes import RequestAlreadySavedError, record_change
from whatshisname.storage.entities import NoSuchEntityError, find_entity
from whatshisname.storage.history import MEMBER_OF_ITS_USER
from whatshisname.storage.tables import CHANGE, ENTITY, ENTRY, ENTRY_VERSION, MEMBER, SESSION

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from sqlalchemy import Connection, RowMapping

    from whatshisname.domain.sessions import Session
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


@dataclass(frozen=True)
class Writer:
    """A user who wrote an entry.

    Attributes:
        user_id: The user.
        name: What the member of that user is called in the campaign now;
            None when they have none there.
    """

    user_id: UUID
    name: str | None


@dataclass(frozen=True)
class JournalEntry:
    """An entry, with who wrote it.

    Attributes:
        id: Its identifier.
        session_id: The session it is for.
        text: Its text, as it is stored.
        written_by: Each user who wrote it, in the order in which they first did.
    """

    id: UUID
    session_id: UUID
    text: str
    written_by: Sequence[Writer]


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
            identifier was saved;
            ``whatshisname.storage.entities.find_entity_written_by`` finds
            the entity it added or wrote about.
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


def find_journal(
    connection: Connection, entity_id: UUID, sessions: Sequence[Session]
) -> list[JournalEntry]:
    """Find the entries of an entity's journal, in the order of their sessions.

    Args:
        connection: What to read with.
        entity_id: The entity's identifier.
        sessions: All sessions of the entity's campaign, in their order.

    Returns:
        The entries, the one for the latest session last; none when nobody
        wrote about the entity.
    """
    found = connection.execute(select(ENTRY).where(ENTRY.c.entity_id == entity_id)).mappings()
    entries = {each["session_id"]: each for each in found}
    written_by = _find_writers(connection, entity_id)
    return [
        JournalEntry(
            id=entry["id"],
            session_id=session.id,
            text=entry["text"],
            written_by=written_by[entry["id"]],
        )
        for session in sessions
        if (entry := entries.get(session.id)) is not None
    ]


def find_latest_sessions(
    connection: Connection, campaign_id: UUID, sessions: Sequence[Session]
) -> Mapping[UUID, UUID]:
    """Find the latest session each of a campaign's entities has an entry for.

    Args:
        connection: What to read with.
        campaign_id: The campaign's identifier.
        sessions: All sessions of the campaign, in their order. The latest is
            the last of them, whenever its entry was written.

    Returns:
        The session, by the entity; nothing for an entity without an entry.
    """
    # By way of the entities, which leaves out the campaign's own journal and
    # finds each entity's entries in an index, without reading their texts.
    statement = (
        select(ENTRY.c.entity_id, ENTRY.c.session_id)
        .join(ENTITY, ENTITY.c.id == ENTRY.c.entity_id)
        .where(ENTITY.c.campaign_id == campaign_id)
    )
    written_about: defaultdict[UUID, list[UUID]] = defaultdict(list)
    for entity_id, session_id in connection.execute(statement):
        written_about[session_id].append(entity_id)
    # A later session takes the place of an earlier one.
    return {
        entity_id: session.id for session in sessions for entity_id in written_about[session.id]
    }


def _find_writers(connection: Connection, entity_id: UUID) -> Mapping[UUID, Sequence[Writer]]:
    """Find who wrote each entry of an entity's journal, by the entry."""
    statement = (
        select(ENTRY.c.id, CHANGE.c.user_id, MEMBER.c.name)
        .select_from(ENTRY)
        .join(ENTRY_VERSION, ENTRY_VERSION.c.id == ENTRY.c.id)
        .join(CHANGE, CHANGE.c.number == ENTRY_VERSION.c.change_number)
        .outerjoin(MEMBER, MEMBER_OF_ITS_USER)
        .where(ENTRY.c.entity_id == entity_id)
        .order_by(CHANGE.c.number)
    )
    changed_by: defaultdict[UUID, list[UUID | None]] = defaultdict(list)
    names: dict[UUID | None, str | None] = {}
    for entry_id, user_id, name in connection.execute(statement):
        changed_by[entry_id].append(user_id)
        names[user_id] = name
    return {
        entry_id: [Writer(user_id, names[user_id]) for user_id in writers(users)]
        for entry_id, users in changed_by.items()
    }
