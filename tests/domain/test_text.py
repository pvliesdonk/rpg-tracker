# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of folding text for matching and sorting."""

import pytest

from whatshisname.domain.text import fold


@pytest.mark.small
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Mira", "mira"),  # case
        ("Éowyn", "eowyn"),  # precomposed accent
        ("E\u0301owyn", "eowyn"),  # combining accent
        ("Straße", "strasse"),  # full case folding, not lower()
        ("ﬁre", "fire"),  # compatibility ligature
        ("℡", "tel"),  # a compatibility character that expands to capitals
        ("Жар-птица", "жар-птица"),  # a script with case and no accents
        ("12 arrows", "12 arrows"),  # nothing to fold
        ("", ""),
    ],
)
def test_fold_ignores_case_and_accents(text: str, expected: str) -> None:
    assert fold(text) == expected


@pytest.mark.small
@pytest.mark.parametrize(
    "text",
    ["Éowyn", "Straße", "ﬁre", "℡", "İstanbul", "\u0301", "Жар-птица", "12 arrows", ""],
)
def test_fold_is_idempotent(text: str) -> None:
    assert fold(fold(text)) == fold(text)
