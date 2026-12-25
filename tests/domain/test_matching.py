# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of which titles match what is typed, and in what order."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from whatshisname.domain.matching import best_matches_first
from whatshisname.domain.text import fold


def matches(typed: str, *titles: str) -> list[str]:
    """The titles that match, of candidates that are nothing but a title."""
    return best_matches_first(titles, typed, title_of=str)


@pytest.mark.small
def test_a_title_that_starts_with_it_comes_first_then_one_with_a_word_that_does() -> None:
    # Offered in the opposite order, with one that does not match.
    found = matches("mill", "Windmill", "The Old Mill", "The brass key", "Miller's rest")

    assert found == ["Miller's rest", "The Old Mill", "Windmill"]


@pytest.mark.small
def test_equally_good_matches_keep_their_order() -> None:
    titles = ["Old Mill", "Windmill", "Mill road", "The Mill", "Millstone", "Sawmill"]

    assert matches("mill", *titles) == [
        "Mill road",
        "Millstone",
        "Old Mill",
        "The Mill",
        "Windmill",
        "Sawmill",
    ]


@pytest.mark.parametrize(
    ("typed", "title"),
    [
        ("EOW", "Éowyn"),  # case and accents, of the title
        ("éow", "Eowyn"),  # and of what was typed
        ("old mi", "The Old Mill"),  # several words, the last unfinished
        ("  old   mi ", "Old Mill"),  # spaces typed too many
        ("old ", "Oldfield"),  # the last word is unfinished, whatever follows it
        ("half elf", "The half-elf"),  # a space for a hyphen
        ("???", "???"),  # nothing but signs
    ],
)
@pytest.mark.small
def test_it_matches_however_it_is_written(typed: str, title: str) -> None:
    assert matches(typed, title) == [title]


@pytest.mark.parametrize(
    "title", ["d'Artagnan", "Half-Artagnan", "The \u201cArtagnan\u201d", "the_Artagnan"]
)
@pytest.mark.small
def test_a_word_starts_after_any_sign(title: str) -> None:
    assert matches("art", "Bart", title) == [title, "Bart"]


# Straight, curly either way, a backtick, an acute accent, three letters that look
# like one, a prime and the full-width form.
@pytest.mark.parametrize(
    "apostrophe", list("'\u2019\u2018\u201b`\u00b4\u02bc\u02bb\u02b9\u2032\uff07")
)
@pytest.mark.small
def test_an_apostrophe_may_be_another_one_or_left_out(apostrophe: str) -> None:
    title = f"Bryn{apostrophe}s rest"

    assert matches("bryn's re", title) == [title]
    assert matches("bryns re", title) == [title]
    assert matches(f"bryn{apostrophe}s re", "Bryn's rest", "Bryns rest") == [
        "Bryn's rest",
        "Bryns rest",
    ]


@pytest.mark.small
def test_what_follows_an_apostrophe_is_still_a_word() -> None:
    assert matches("thar", "Lothar", "K'thar") == ["K'thar", "Lothar"]


@pytest.mark.small
def test_only_an_apostrophe_may_be_left_out() -> None:
    assert matches("halfelf", "Half-elf", "Half elf", "Half 'elf'") == []


@pytest.mark.small
def test_a_quotation_mark_in_front_does_not_keep_a_title_from_starting_with_it() -> None:
    title = "\u201cOld\u201d Tom"

    assert matches("old", "The Old Mill", title) == [title, "The Old Mill"]


# The last two are only an accent: a combining one, and one that stands alone.
@pytest.mark.parametrize("typed", ["", "  ", "\u0301", "\u00b4"])
@pytest.mark.small
def test_nothing_matches_before_anything_is_typed(typed: str) -> None:
    assert matches(typed, "The Old Mill", "???") == []


@pytest.mark.small
def test_words_that_are_not_beside_each_other_do_not_match() -> None:
    assert matches("old mill", "Old water mill", "Mill, old") == []


# Medium, since Hypothesis reads and writes its own files in .hypothesis/.
@pytest.mark.medium
@given(st.text(min_size=1), st.data())
def test_a_title_is_found_at_every_moment_while_it_is_typed(
    title: str, data: st.DataObject
) -> None:
    typed = title[: data.draw(st.integers(1, len(title)))]
    # Spaces and accents alone are nothing typed yet, as above.
    if fold(typed).strip():
        assert matches(typed, title) == [title]
