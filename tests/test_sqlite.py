# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Hold a developer's machine and CI to the SQLite the notebook is designed on."""

from __future__ import annotations

import sqlite3
import sys

import pytest

from whatshisname.storage.engines import OLDEST_SQLITE


@pytest.mark.small
def test_python_carries_the_sqlite_the_storage_design_needs() -> None:
    oldest = ".".join(map(str, OLDEST_SQLITE))
    assert sqlite3.sqlite_version_info >= OLDEST_SQLITE, (
        f"this Python carries SQLite {sqlite3.sqlite_version}, older than {oldest}; "
        f"run `uv python upgrade {sys.version_info.major}.{sys.version_info.minor}` "
        "(README.md, Development)"
    )
