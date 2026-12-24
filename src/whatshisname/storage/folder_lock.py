# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Keeps the data folder to one server, or to one command that needs it stopped.

What it is for is in ``docs/design/storage.md``, One server on a folder; that
it holds between containers and ends with its process, in
``docs/design/reference/container-data-folder.md``.
"""

import fcntl
import os
from typing import TYPE_CHECKING, Self

if TYPE_CHECKING:
    from pathlib import Path


class FolderLock:
    """The lock on a data folder, held until it is released or the process ends.

    It is on the folder itself, so it leaves no file there. It stops only
    whoever asks for it: every file in the folder can be read and written as
    before.
    """

    def __init__(self, descriptor: int) -> None:
        """Keep the lock; ``take`` is what gets one.

        Args:
            descriptor: The open folder that has it.
        """
        self._descriptor: int | None = descriptor

    @classmethod
    def take(cls, folder: Path) -> Self:
        """Take the folder's lock, or fail at once when something has it.

        Args:
            folder: The data folder.

        Returns:
            The lock.

        Raises:
            BlockingIOError: Something has it, in this process or in another.
            OSError: The folder cannot be opened, or its file system has no
                such locks.
        """
        # SonarQube takes the path for one an attacker chose (pythonsecurity:S8707).
        # It is the folder the operator named, and nothing is read or written.
        descriptor = os.open(folder, os.O_RDONLY)  # NOSONAR
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            os.close(descriptor)
            raise
        return cls(descriptor)

    def release(self) -> None:
        """Let the next one have the folder; a second time does nothing.

        The system may have given the descriptor's number to another file by
        then.
        """
        if self._descriptor is None:
            return
        descriptor, self._descriptor = self._descriptor, None
        os.close(descriptor)
