# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Text rules shared by matching, searching and sorting."""

import os
import unicodedata


def fold(text: str) -> str:
    """Return the form of a text used to match and sort names.

    Two texts that differ only in case or in accents fold to the same string,
    so "Éowyn", "eowyn" and "EOWYN" all match one another.

    Args:
        text: The text as a person wrote it.

    Returns:
        The text case-folded, with compatibility characters expanded and
        accents removed.
    """
    folded = _fold_once(text)
    # Expanding a compatibility character can yield capitals ("℡" becomes
    # "TEL"), so one pass is not always enough to reach a stable form.
    while (again := _fold_once(folded)) != folded:
        folded = again
    return folded


def _fold_once(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))
