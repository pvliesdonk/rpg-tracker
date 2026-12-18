# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tell from a list of changed files whether CI should build the image.

A pull request builds the image only when its recipe changes (``RECIPE``).
A push to ``main`` builds, and then publishes, when anything that goes into
the image changes: the Dockerfile, ``.dockerignore``, or a path
``.dockerignore`` lets into the build context. That list is read from
``.dockerignore`` itself, so it cannot drift from what Docker copies
(docs/superpowers/specs/2026-12-18-publish-image-design.md).

The script runs on the CI runner's own Python with the standard library
only, before any project dependency is installed.

Usage: ``git diff --name-only BASE HEAD | python3 -m scripts.image_inputs pr|main``
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING, TextIO

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

#: The file that lists what goes into the build context.
DOCKERIGNORE = ".dockerignore"

#: What a pull request must change for CI to build and check the image.
RECIPE: tuple[str, ...] = (
    "Dockerfile",
    DOCKERIGNORE,
    "compose.yaml",
    ".python-version",
    "client/.node-version",
    "Makefile",
    ".github/workflows/ci.yml",
    "scripts/image_inputs.py",
)

_ALWAYS_IN_IMAGE: tuple[str, ...] = ("Dockerfile", DOCKERIGNORE)
_WILDCARDS = frozenset("*?[")


def context_paths(dockerignore: str) -> tuple[str, ...]:
    """The paths ``.dockerignore`` lets into the build context.

    Args:
        dockerignore: The text of a ``.dockerignore`` that excludes
            everything and allows paths back with ``!`` lines.

    Returns:
        Each allowed path, without a leading ``/`` or ``./`` or a trailing
        ``/``, in file order.

    Raises:
        ValueError: An allow line holds a wildcard, which this script does
            not match the way Docker does.
    """
    paths: list[str] = []
    for line in dockerignore.splitlines():
        entry = line.strip()
        if not entry.startswith("!"):
            continue
        if _WILDCARDS & set(entry):
            message = f"cannot match a wildcard allow line in .dockerignore: {entry}"
            raise ValueError(message)
        paths.append(_normalised(entry[1:]))
    return tuple(paths)


def _normalised(path: str) -> str:
    """``path`` as Docker reads it: no leading ``/`` or ``./``, no trailing ``/``."""
    path = path.removeprefix("./").lstrip("/")
    return path.rstrip("/")


def _under(path: str, entries: Iterable[str]) -> bool:
    """Whether ``path`` is one of ``entries`` or inside one of them."""
    return any(path == entry or path.startswith(f"{entry}/") for entry in entries)


def changes_recipe(changed: Iterable[str]) -> bool:
    """Whether a pull request with these changed files must build the image.

    Args:
        changed: Repository-relative paths of the changed files.

    Returns:
        ``True`` when one of them is part of the image's recipe.
    """
    return any(_under(path, RECIPE) for path in changed)


def changes_image(changed: Iterable[str], dockerignore: str) -> bool:
    """Whether a push to ``main`` with these changed files changes the image.

    Args:
        changed: Repository-relative paths of the changed files.
        dockerignore: The text of the repository's ``.dockerignore``.

    Returns:
        ``True`` when one of them goes into the image.
    """
    entries = (*_ALWAYS_IN_IMAGE, *context_paths(dockerignore))
    return any(_under(path, entries) for path in changed)


def main(
    argv: Sequence[str] | None = None,
    stdin: TextIO = sys.stdin,
    root: Path = Path(),
) -> int:
    """Print ``true`` or ``false``: whether to build the image.

    Args:
        argv: One argument, ``pr`` or ``main``; the process's own when ``None``.
        stdin: The changed paths, one per line.
        root: The repository root, where ``.dockerignore`` is read.

    Returns:
        The exit status: 0, or 2 for a wrong argument.
    """
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 1 or arguments[0] not in {"pr", "main"}:
        sys.stderr.write("usage: python3 -m scripts.image_inputs pr|main < changed-paths\n")
        return 2
    changed = [line.strip() for line in stdin if line.strip()]
    if arguments[0] == "pr":
        build = changes_recipe(changed)
    else:
        build = changes_image(changed, (root / DOCKERIGNORE).read_text(encoding="utf-8"))
    sys.stdout.write("true\n" if build else "false\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
