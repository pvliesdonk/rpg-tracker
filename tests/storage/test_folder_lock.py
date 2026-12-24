# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The lock on a data folder, on a real one."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

import pytest

from whatshisname.storage.folder_lock import FolderLock

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.medium


def test_a_locked_folder_is_refused_until_it_is_released(tmp_path: Path) -> None:
    first = FolderLock.take(tmp_path)
    with pytest.raises(BlockingIOError):
        FolderLock.take(tmp_path)

    first.release()

    FolderLock.take(tmp_path).release()


def test_releasing_twice_closes_nothing_else(tmp_path: Path) -> None:
    # serve closes the database, and so the lock, once more after the application has.
    lock = FolderLock.take(tmp_path)
    lock.release()
    # It gets the lowest number that is free: the one the lock had.
    another = os.open(tmp_path, os.O_RDONLY)

    lock.release()

    os.close(another)
