# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""A clock a test moves by hand, for code that takes ``time.monotonic`` as a parameter."""


class FakeClock:
    """Seconds from a fixed point, which pass only when a test says so.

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
