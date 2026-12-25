# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The users the notebook knows: whoever has logged in.

When a login makes one, and what it records, is in ``docs/design/login.md``,
The user behind a login.
"""

from typing import TYPE_CHECKING
from uuid import uuid7

from sqlalchemy import select

from whatshisname.storage.changes import record_change
from whatshisname.storage.tables import USER

if TYPE_CHECKING:
    from uuid import UUID

    from sqlalchemy import Connection

    from whatshisname.storage.engines import Database


def find_or_add_user(database: Database, *, issuer: str, subject: str) -> UUID:
    """Find who logged in, and add them when this is their first login.

    A first login is a change in the notebook's own history, made by the user
    it adds. A later one records nothing. Each waits for the write before it,
    so two first logins at once add one user.

    Args:
        database: The open database.
        issuer: The login service that says who they are.
        subject: Its name for them, the same at every login.

    Returns:
        The user's identifier.

    Raises:
        sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
    """
    new = uuid7()
    with record_change(database, user_id=new, campaign_id=None) as write:
        known: UUID | None = write.connection.scalar(
            select(USER.c.id).where(USER.c.issuer == issuer, USER.c.subject == subject)
        )
        if known is not None:
            return known
        write.add(USER, {"id": new, "issuer": issuer, "subject": subject})
    return new


def find_subject(connection: Connection, user_id: UUID) -> str:
    """Find what the login service knows a user by.

    Args:
        connection: What to read with.
        user_id: The user's identifier.

    Returns:
        The subject, exactly as the login service gave it.

    Raises:
        sqlalchemy.exc.NoResultFound: There is no such user.
    """
    subject: str = connection.execute(
        select(USER.c.subject).where(USER.c.id == user_id)
    ).scalar_one()
    return subject
