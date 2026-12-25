# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Which titles match what a user is typing, and which of them come first."""

import re
from typing import TYPE_CHECKING, Final

from whatshisname.domain.text import fold

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

# What stands between two words: anything but a letter or a digit, so that
# "O'Brien" and "half-elf" are two words each, whichever apostrophe or hyphen
# was typed.
_BETWEEN_WORDS: Final = re.compile(r"[\W_]+")


def best_matches_first[Titled](
    candidates: Iterable[Titled], typed: str, *, title_of: Callable[[Titled], str]
) -> list[Titled]:
    """Find what has a title that matches a text, the best matches first.

    Case, accents and what stands between words make no difference. First come
    the titles that start with the text, then those with a later word that
    starts with it, then the others that contain it. The text may have several
    words, of which the last may be unfinished: "old mi" finds "The Old Mill".
    A text without a letter or a digit, such as "???", is looked for as it is.

    Args:
        candidates: What to choose from, in the order in which equally good
            matches are to come.
        typed: What the user typed so far.
        title_of: Gives the title of a candidate.

    Returns:
        Those that match, each once; none when the text is blank.
    """
    comparable = _words if _words(typed) else _signs
    sought = comparable(typed)
    if not sought:
        return []
    starting: list[Titled] = []
    with_a_word: list[Titled] = []
    containing: list[Titled] = []
    for candidate in candidates:
        title = comparable(title_of(candidate))
        if title.startswith(sought):
            starting.append(candidate)
        elif f" {sought}" in title:
            with_a_word.append(candidate)
        elif sought in title:
            containing.append(candidate)
    return starting + with_a_word + containing


def _words(text: str) -> str:
    """The folded words of a text, with one space between each two."""
    return _BETWEEN_WORDS.sub(" ", fold(text)).strip()


def _signs(text: str) -> str:
    """The folded text with its signs, and one space wherever it has any."""
    return " ".join(fold(text).split())
