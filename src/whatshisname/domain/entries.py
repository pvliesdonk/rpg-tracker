# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""How the text of an entry grows when someone adds to it.

What the rules are for is in ``docs/design/storage.md``, Adding text to an entry.
"""

from typing import Final

BETWEEN_ADDITIONS: Final = "\n\n"
"""What comes between two additions: an empty line, so that each is a paragraph of its own."""


class BlankTextError(Exception):
    """There is no text in what someone adds."""


def with_text_added(present: str, added: str) -> str:
    """Put text after what an entry holds.

    Both stay exactly as they were typed, line breaks at their ends included:
    the empty line comes between them whatever they end and begin with.

    Args:
        present: What the entry holds; empty for an entry still to be made.
        added: The text to add.

    Returns:
        The whole text of the entry.

    Raises:
        BlankTextError: What is added is empty, or only spaces and line breaks.
    """
    if not added.strip():
        message = "there is no text to add"
        raise BlankTextError(message)
    return f"{present}{BETWEEN_ADDITIONS}{added}" if present else added
