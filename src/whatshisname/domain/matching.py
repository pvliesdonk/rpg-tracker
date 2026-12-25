# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Which titles match what a user is typing, and which of them come first."""

import re
from typing import TYPE_CHECKING, Final

from whatshisname.domain.text import fold

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

# What stands between two words: anything but a letter or a digit, so that
# "half-elf" is two words, whichever hyphen was typed.
_BETWEEN_WORDS: Final = re.compile(r"[\W_]+")

# What keyboards and word processors give for an apostrophe: the curly quotation
# marks, the backtick, the acute accent, the letters that look like one, the
# prime and the full-width form.
_APOSTROPHES: Final = str.maketrans(
    dict.fromkeys("\u2019\u2018\u201b`\u00b4\u02bc\u02bb\u02b9\u2032\uff07", "'")
)
_APOSTROPHE_IN_A_WORD: Final = re.compile(r"(?<=[^\W_])'(?=[^\W_])")


def best_matches_first[Titled](
    candidates: Iterable[Titled], typed: str, *, title_of: Callable[[Titled], str]
) -> list[Titled]:
    """Find what has a title that matches a text, the best matches first.

    Case, accents and what stands between words make no difference. First come
    the titles that start with the text, then those with a later word that
    starts with it, then the others that contain it. The text may have several
    words, of which the last always counts as unfinished, also with a space
    after it: "old mi" finds "The Old Mill", and "old " finds "Oldfield".
    An apostrophe inside a word may be left out, and what follows it is also a
    word: "obrien" and "brien" both find "O'Brien".
    A text without a letter or a digit, such as "???", is looked for as it is.

    Args:
        candidates: What to choose from, in the order in which equally good
            matches are to come.
        typed: What the user typed so far.
        title_of: Gives the title of a candidate.

    Returns:
        Those that match, each once; none when the text is blank.
    """
    readings = _words if any(_words(typed)) else _signs
    sought = readings(typed)
    if not any(sought):
        return []
    starting: list[Titled] = []
    with_a_word: list[Titled] = []
    containing: list[Titled] = []
    for candidate in candidates:
        titles = readings(title_of(candidate))
        if _has(titles, sought, str.startswith):
            starting.append(candidate)
        elif _has(titles, sought, _has_a_word_that_starts):
            with_a_word.append(candidate)
        elif _has(titles, sought, str.__contains__):
            containing.append(candidate)
    return starting + with_a_word + containing


def _has(titles: set[str], sought: set[str], matches: Callable[[str, str], bool]) -> bool:
    """Whether a title matches in one of the ways to read it and what was typed."""
    return any(matches(title, text) for title in titles for text in sought)


def _has_a_word_that_starts(title: str, text: str) -> bool:
    """Whether a later word of a title starts with a text."""
    return f" {text}" in title


def _words(text: str) -> set[str]:
    """The folded words of a text, with one space between each two.

    Read in two ways when a word has an apostrophe inside: as two words, and as
    one without it.
    """
    # Before folding, which turns the acute accent into a space.
    folded = fold(text.translate(_APOSTROPHES))
    ways = {folded, _APOSTROPHE_IN_A_WORD.sub("", folded)}
    return {_BETWEEN_WORDS.sub(" ", way).strip() for way in ways}


def _signs(text: str) -> set[str]:
    """The folded text with its signs, and one space wherever it has any."""
    return {" ".join(fold(text).split())}
