# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""How an identifier, a moment and a date are stored, and what refuses any other form.

Decision record 0010 has the forms; ``docs/design/reference/sqlite-values.md``
how SQLite and Python behave here.
"""

from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, override
from uuid import UUID

from sqlalchemy import CheckConstraint, Column, LargeBinary, Text, TypeDecorator

if TYPE_CHECKING:
    from sqlalchemy import Dialect


def moment_text(moment: datetime) -> str:
    """Write a moment as the notebook does everywhere, cut off at the millisecond.

    Args:
        moment: The moment, in a time zone.

    Returns:
        UTC text such as ``2026-12-23T20:14:07.312Z``.
    """
    return moment.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class Identifier(TypeDecorator[UUID]):
    """A UUID, stored as its 16 bytes."""

    impl = LargeBinary
    cache_ok = True

    @override
    def process_bind_param(self, value: UUID | None, dialect: Dialect) -> bytes | None:
        """Turn a UUID into its bytes."""
        return None if value is None else value.bytes

    @override
    def process_result_value(self, value: bytes | None, dialect: Dialect) -> UUID | None:
        """Turn the bytes back into a UUID."""
        return None if value is None else UUID(bytes=value)


class Moment(TypeDecorator[datetime]):
    """A moment, stored as UTC text to the millisecond: ``2026-12-23T20:14:07.312Z``."""

    impl = Text
    cache_ok = True

    @override
    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> str | None:
        """Turn a moment into its text, cutting off what is finer than a millisecond.

        Raises:
            ValueError: The moment does not say its time zone.
        """
        if value is None:
            return None
        if value.tzinfo is None:
            message = "a moment without a time zone cannot be stored"
            raise ValueError(message)
        return moment_text(value)

    @override
    def process_result_value(self, value: str | None, dialect: Dialect) -> datetime | None:
        """Turn the text back into a moment, in UTC."""
        return None if value is None else datetime.fromisoformat(value)


class CalendarDate(TypeDecorator[date]):
    """A date without a time or a time zone, stored as its text: ``2026-12-23``."""

    impl = Text
    cache_ok = True

    @override
    def process_bind_param(self, value: date | None, dialect: Dialect) -> str | None:
        """Turn a date into its text."""
        return None if value is None else value.isoformat()

    @override
    def process_result_value(self, value: str | None, dialect: Dialect) -> date | None:
        """Turn the text back into a date."""
        return None if value is None else date.fromisoformat(value)


def identifier_column(name: str, *, nullable: bool = False) -> Column[UUID]:
    """Declare a column that holds an identifier, with the CHECK that says so.

    Args:
        name: The column's name.
        nullable: Whether a row may leave it empty.

    Returns:
        The column.
    """
    return Column(
        name,
        Identifier,
        CheckConstraint(f"length({name}) = 16", name=name),
        nullable=nullable,
    )


def moment_column(name: str) -> Column[datetime]:
    """Declare a column that holds a moment, with the CHECK that says so.

    Args:
        name: The column's name.

    Returns:
        The column.
    """
    # IS and not =, which lets through whatever strftime answers null to.
    return Column(
        name,
        Moment,
        CheckConstraint(f"{name} IS strftime('%Y-%m-%dT%H:%M:%fZ', {name})", name=name),
        nullable=False,
    )


def date_column(name: str) -> Column[date]:
    """Declare a column that holds a date, with the CHECK that says so.

    Args:
        name: The column's name.

    Returns:
        The column.
    """
    # IS and not =, as for a moment.
    return Column(
        name,
        CalendarDate,
        CheckConstraint(f"{name} IS strftime('%Y-%m-%d', {name})", name=name),
        nullable=False,
    )
