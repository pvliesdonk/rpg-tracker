# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of how the text of an entry grows."""

import pytest

from whatshisname.domain.entries import BlankTextError, with_text_added

pytestmark = pytest.mark.small


@pytest.mark.parametrize(
    ("present", "added", "whole"),
    [
        pytest.param("", " It creaks. \n", " It creaks. \n", id="the first text"),
        pytest.param(
            "It creaks.", "It burns.", "It creaks.\n\nIt burns.", id="after an empty line"
        ),
        pytest.param(
            "It creaks.\r\n\r\n",
            "\n  It burns.\n",
            "It creaks.\r\n\r\n\n\n\n  It burns.\n",
            id="line breaks at the ends stay",
        ),
    ],
)
def test_text_is_added_after_an_empty_line_and_both_stay_as_typed(
    present: str, added: str, whole: str
) -> None:
    assert with_text_added(present, added) == whole


@pytest.mark.parametrize("present", ["", "It creaks."])
@pytest.mark.parametrize("added", ["", " \t\r\n\N{NO-BREAK SPACE}"])
def test_blank_text_is_refused(present: str, added: str) -> None:
    with pytest.raises(BlankTextError):
        with_text_added(present, added)
