# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The sessions of a campaign.

What a start does when others start one too is in ``docs/design/storage.md``,
Starting a session.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from sqlalchemy import func, select

from whatshisname.domain.sessions import (
    Session,
    date_and_place_after,
    in_order,
    session_already_started,
)
from whatshisname.storage.changes import record_change
from whatshisname.storage.tables import CHANGE, SESSION, SESSION_VERSION

if TYPE_CHECKING:
    import datetime as dt

    from sqlalchemy import Connection

    from whatshisname.storage.changes import Write
    from whatshisname.storage.engines import Database


@dataclass(frozen=True)
class SessionStart:
    """What a user says of a session they start.

    Attributes:
        campaign_id: The campaign it is in.
        follows: The latest session the user's phone knows; None when it knows
            of none.
        date: The date on that phone.
    """

    campaign_id: UUID
    follows: UUID | None
    date: dt.date


@dataclass(frozen=True)
class StartedSession:
    """What became of a start.

    Attributes:
        session_id: The session it means.
        already_started: Whether it was there before this start.
    """

    session_id: UUID
    already_started: bool


def start_session(database: Database, start: SessionStart, *, user_id: UUID) -> StartedSession:
    """Start the session that follows another, or find the one already started.

    Args:
        database: The open database.
        start: The start.
        user_id: The user who starts it. That they may, and that there is such
            a campaign, is for the caller to know.

    Returns:
        The session, and whether it was there already; no change is then recorded.

    Raises:
        whatshisname.domain.sessions.SessionMovedOnError: Nobody can tell
            which session the start means. Nothing is written.
        sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
    """
    with record_change(database, user_id=user_id, campaign_id=start.campaign_id) as write:
        return start_session_within(write, start)


def start_session_within(write: Write, start: SessionStart) -> StartedSession:
    """Start a session as part of a change that does more, such as adding text to it.

    It decides in the write's database transaction, so of two starts at the
    same moment the second finds the session of the first.

    Args:
        write: The write, in the history of the start's campaign.
        start: The start.

    Returns:
        The session, and whether it was there already.

    Raises:
        whatshisname.domain.sessions.SessionMovedOnError: Nobody can tell
            which session the start means.
        sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
    """
    sessions = find_sessions(write.connection, start.campaign_id)
    already = session_already_started(sessions, start.follows)
    if already is not None:
        return StartedSession(already.id, already_started=True)
    date, place = date_and_place_after(sessions[-1] if sessions else None, start.date)
    session_id = uuid7()
    write.add(
        SESSION,
        {
            "id": session_id,
            "campaign_id": start.campaign_id,
            "date": date,
            "title": None,
            "place": place,
        },
    )
    return StartedSession(session_id, already_started=False)


def find_sessions(connection: Connection, campaign_id: UUID) -> list[Session]:
    """Find a campaign's sessions, each with when it started.

    Args:
        connection: What to read with. In a write it misses the sessions that
            write added, whose change is not recorded yet.
        campaign_id: The campaign's identifier.

    Returns:
        The sessions in their order, the latest last.
    """
    # The change that made a session is the one of its first version, by number:
    # a later one can have an earlier moment, when the clock was set back.
    made_by = (
        select(func.min(SESSION_VERSION.c.change_number))
        .where(SESSION_VERSION.c.id == SESSION.c.id)
        .scalar_subquery()
    )
    statement = (
        select(
            SESSION.c.id,
            SESSION.c.date,
            SESSION.c.title,
            SESSION.c.place,
            CHANGE.c.moment.label("started"),
        )
        .select_from(SESSION)
        .join(CHANGE, CHANGE.c.number == made_by)
        .where(SESSION.c.campaign_id == campaign_id)
    )
    return in_order(Session(**row) for row in connection.execute(statement).mappings())
