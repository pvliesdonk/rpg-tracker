# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The OpenSSF criteria map covers every criterion of its reference, once.

docs/contribute/openssf-criteria-map.md has one row per criterion at the
passing, silver and gold levels; the criteria themselves are listed in
docs/design/reference/openssf-best-practices-criteria.md. A criterion the
map leaves out, or a row the reference does not name, would make the map
claim coverage it does not have.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / "docs/design/reference/openssf-best-practices-criteria.md"
MAP = ROOT / "docs/contribute/openssf-criteria-map.md"
LEVELS = ("Passing", "Silver", "Gold")
VERDICTS = {"Met", "Not yet", "Trade-off", "N/A"}


def _sections(text: str, marker: str) -> dict[str, str]:
    """Split text at headings that start with `marker` and name a level.

    Args:
        text: The markdown to split.
        marker: The heading prefix, such as ``"### "``.

    Returns:
        Each level's name mapped to the text under its heading.
    """
    pattern = rf"^{re.escape(marker)}({'|'.join(LEVELS)})\b.*$"
    parts = re.split(pattern, text, flags=re.MULTILINE)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}


@pytest.mark.medium
@pytest.mark.parametrize("level", LEVELS)
def test_the_map_has_one_row_per_criterion_of_the_level(level: str) -> None:
    reference = _sections(REFERENCE.read_text(encoding="utf-8"), "### ")[level]
    expected = re.findall(r"^- `([A-Za-z0-9_]+)`:", reference, flags=re.MULTILINE)
    rows = re.findall(
        r"^\| `([A-Za-z0-9_]+)` \|",
        _sections(MAP.read_text(encoding="utf-8"), "## ")[level],
        flags=re.MULTILINE,
    )

    assert expected, f"no {level} criteria found in the reference"
    assert sorted(rows) == sorted(expected)


@pytest.mark.medium
def test_every_row_gives_a_known_verdict() -> None:
    verdicts = re.findall(
        r"^\| `[A-Za-z0-9_]+` \| [A-Z ]+ \| ([^|]+?) \|",
        MAP.read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )

    assert verdicts, "no rows found in the map"
    assert set(verdicts) <= VERDICTS
