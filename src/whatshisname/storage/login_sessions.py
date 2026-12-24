# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The login sessions, kept in the database so that they outlive a restart.

What ends one, and what the clock and a failing database do to it, is in
``docs/design/storage.md``, Login sessions.
"""

import hashlib
import logging
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Final

from sqlalchemy import and_, delete, insert, not_, select, update
from sqlalchemy.exc import SQLAlchemyError

from whatshisname.storage.changes import wall_clock
from whatshisname.storage.engines import write_without_waiting
from whatshisname.storage.tables import LOGIN_SESSION

if TYPE_CHECKING:
    from collections.abc import Callable
    from uuid import UUID

    from sqlalchemy import ColumnElement

    from whatshisname.storage.engines import Database

_LOG: Final = logging.getLogger(__name__)

_ID_BYTES: Final = 32
"""256 random bits per login session id; OWASP asks for at least 128 when generating your own."""

_USES_WRITTEN: Final = 60
"""How often at most a use is written in one idle timeout.

A login session can so end this fraction of its idle timeout too early.
"""

_CLOCK_SLACK: Final = timedelta(minutes=1)
"""How far ahead of the clock a stored moment may be.

Two requests at once and a small correction of the clock need a little of it.
"""

_EPOCH: Final = datetime(1970, 1, 1, tzinfo=UTC)


@dataclass(frozen=True)
class LoginSession:
    """What a live login session says of who is asking.

    Attributes:
        user_id: The user it belongs to.
        name: The name the login service gave them at this login.
    """

    user_id: UUID
    name: str


class LoginSessions:
    """The login sessions of one database, each behind a random id.

    Every method reads or writes the database, so none belongs on an event
    loop.

    Attributes:
        database: The database they are in.
    """

    def __init__(
        self,
        database: Database,
        *,
        idle: timedelta,
        absolute: timedelta,
        clock: Callable[[], datetime] = wall_clock,
    ) -> None:
        """Keep the database, and when a login session ends.

        Args:
            database: The open database.
            idle: Time without a request after which a login session ends.
            absolute: Time after the login after which it ends, used or not.
            clock: Tells the moment, which is in a time zone.
        """
        self.database = database
        self._idle = idle
        self._absolute = absolute
        self._clock = clock

    def begin(self, *, user_id: UUID, name: str) -> str:
        """Begin a login session under a fresh id, and remove every ended one.

        Args:
            user_id: The user who logged in.
            name: The name the login service gave them.

        Returns:
            The login session's id, for the user's browser alone: the
            database gets its hash.

        Raises:
            sqlalchemy.exc.SQLAlchemyError: The database cannot be written.
        """
        session_id = secrets.token_urlsafe(_ID_BYTES)
        with self.database.writer.begin() as connection:
            now = self._clock()
            connection.execute(delete(LOGIN_SESSION).where(not_(self._is_live(now))))
            connection.execute(
                insert(LOGIN_SESSION).values(
                    id_hash=_hash(session_id),
                    user_id=user_id,
                    name=name,
                    began=now,
                    last_used=now,
                )
            )
        return session_id

    def find(self, session_id: str) -> LoginSession | None:
        """Look a live login session up, and count this as a use of it.

        It waits for no write. When the use cannot be written, it is found
        all the same.

        Args:
            session_id: The id the browser sent.

        Returns:
            The login session, or ``None`` when the id is unknown or the
            login session has ended.

        Raises:
            sqlalchemy.exc.SQLAlchemyError: The database cannot be read.
        """
        id_hash = _hash(session_id)
        now = self._clock()
        with self.database.reader.begin() as connection:
            found = connection.execute(
                select(LOGIN_SESSION).where(LOGIN_SESSION.c.id_hash == id_hash, self._is_live(now))
            ).one_or_none()
        if found is None:
            return None
        if now - found.last_used >= self._idle / _USES_WRITTEN:
            self._write_use(id_hash, now)
        return LoginSession(user_id=found.user_id, name=found.name)

    def end(self, session_id: str) -> None:
        """End a login session now, as logging out does; an unknown id is ignored.

        Args:
            session_id: The id the browser sent.

        Raises:
            sqlalchemy.exc.SQLAlchemyError: The database cannot be written,
                so the login session has not ended.
        """
        with self.database.writer.begin() as connection:
            connection.execute(
                delete(LOGIN_SESSION).where(LOGIN_SESSION.c.id_hash == _hash(session_id))
            )

    def _write_use(self, id_hash: bytes, now: datetime) -> None:
        """Write that a login session is used now, unless that fails or would have to wait."""
        this_use = (
            update(LOGIN_SESSION)
            .where(LOGIN_SESSION.c.id_hash == id_hash, LOGIN_SESSION.c.last_used < now)
            .values(last_used=now)
        )
        try:
            with write_without_waiting(self.database) as connection:
                connection.execute(this_use)
        except (SQLAlchemyError, sqlite3.Error) as error:
            # The next request tries again. The first line says what failed.
            _LOG.warning(
                "The use of a login session was not saved: %s", str(error).partition("\n")[0]
            )

    def _is_live(self, now: datetime) -> ColumnElement[bool]:
        """Match the login sessions inside both timeouts, and not begun or used in the future."""
        began, last_used = LOGIN_SESSION.c.began, LOGIN_SESSION.c.last_used
        latest = now + _CLOCK_SLACK
        return and_(
            began > _before(now, self._absolute),
            last_used > _before(now, self._idle),
            began <= latest,
            last_used <= latest,
        )


def _hash(session_id: str) -> bytes:
    """Turn an id into what the database keeps of it.

    A slow or salted hash is for what can be guessed, such as a password. An
    id is 256 random bits, so SHA-256 cannot be undone by trying.
    """
    return hashlib.sha256(session_id.encode()).digest()


def _before(now: datetime, span: timedelta) -> datetime:
    """Go back in time, to 1970 at most: an operator may set any number of hours."""
    return now - min(span, now - _EPOCH)
