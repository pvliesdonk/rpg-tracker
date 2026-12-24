# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Hold a developer's machine and CI to the SQLite the notebook is designed on."""

from __future__ import annotations

import sqlite3
import sys

import pytest


@pytest.mark.small
def test_python_carries_the_sqlite_the_storage_design_needs() -> None:
    # The same release stands in the Makefile's IMAGE_CHECK, for the image.
    assert sqlite3.sqlite_version_info >= (3, 55, 0), (
        f"this Python carries SQLite {sqlite3.sqlite_version}, older than 3.55.0; "
        f"run `uv python upgrade {sys.version_info.major}.{sys.version_info.minor}` "
        "(README.md, Development)"
    )
