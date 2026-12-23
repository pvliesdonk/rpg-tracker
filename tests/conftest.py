# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What holds for every test of the server and the scripts."""

import logging
from typing import TYPE_CHECKING

import pytest

from whatshisname.storage.engines import open_database
from whatshisname.storage.revisions import make_database

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from whatshisname.storage.engines import Database


@pytest.fixture(autouse=True)
def _notebook_log_as_it_was() -> Iterator[None]:
    """Undo what a test that starts the server in-process sets on the notebook's log."""
    log = logging.getLogger("whatshisname")
    handlers, level = log.handlers[:], log.level
    yield
    log.handlers[:] = handlers
    log.setLevel(level)


@pytest.fixture
def database(tmp_path: Path) -> Iterator[Database]:
    """A new database, open."""
    make_database(tmp_path / "notebook.db")
    opened = open_database(tmp_path / "notebook.db")
    yield opened
    opened.close()
