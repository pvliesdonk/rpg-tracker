# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Clocks a test controls, for code that takes one as a parameter."""

from datetime import UTC, datetime, timedelta


class FakeClock:
    """Stands in for ``time.monotonic``: seconds, which pass only when a test says so.

    It keeps ``time.monotonic``'s contract that matters to its callers: a
    float that never goes backwards.
    """

    def __init__(self, start: float = 1000.0) -> None:
        """Start at ``start`` seconds.

        Args:
            start: The first reading.
        """
        self.now = start

    def __call__(self) -> float:
        """Read the clock.

        Returns:
            The current reading.
        """
        return self.now

    def advance(self, seconds: float) -> None:
        """Let time pass.

        Args:
            seconds: How long; never negative.

        Raises:
            ValueError: ``seconds`` is negative.
        """
        if seconds < 0:
            message = "a monotonic clock never goes backwards"
            raise ValueError(message)
        self.now += seconds


class FakeWallClock:
    """Stands in for ``wall_clock`` of the storage package: a moment, in UTC.

    Each reading is a second after the one before it, so a test sees in which
    order they were taken.
    """

    def __init__(self, start: datetime = datetime(2026, 12, 23, 20, 14, 7, tzinfo=UTC)) -> None:
        """Have the first reading be ``start``.

        Args:
            start: The first reading, in UTC.
        """
        self.next = start

    def __call__(self) -> datetime:
        """Read the clock.

        Returns:
            The current reading.
        """
        reading = self.next
        self.next += timedelta(seconds=1)
        return reading
