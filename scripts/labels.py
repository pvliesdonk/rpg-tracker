# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Print the commands that make the repository's labels match .github/labels.toml.

Each label becomes one ``gh label create --force`` command, which creates the
label or updates its colour and description. The script only prints: the
owner reads the commands and runs them, so nothing changes on GitHub before it
is approved. A label on GitHub that the file does not list is left alone.

Usage: ``python -m scripts.labels [path] | sh``
"""

import argparse
import re
import shlex
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

DEFAULT_PATH = Path(".github/labels.toml")

_COLOR = re.compile(r"[0-9a-f]{6}")
# GitHub refuses a longer description.
_MAX_DESCRIPTION = 100


@dataclass(frozen=True)
class Label:
    """One label as GitHub keeps it."""

    name: str
    color: str
    description: str


def parse(text: str) -> list[Label]:
    """Read the labels from the text of a labels file.

    Args:
        text: The file's text, in TOML: a ``[[label]]`` table per label, each
            with a name, a colour of six lower-case hex digits and a
            description of at most 100 characters.

    Returns:
        The labels, in the order the file lists them.

    Raises:
        ValueError: If the text is not TOML, a label lacks a field or has one
            of the wrong kind, a colour is not six lower-case hex digits, a
            description is too long, or two labels share a name.
    """
    try:
        document = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        message = f"not TOML: {error}"
        raise ValueError(message) from error
    tables = document.get("label")
    if not isinstance(tables, list) or not tables:
        message = "no [[label]] tables"
        raise ValueError(message)

    labels: list[Label] = []
    seen: set[str] = set()
    for number, table in enumerate(tables, start=1):
        label = _label(number, table)
        if label.name.casefold() in seen:
            message = f"label {number}: {label.name!r} is listed twice"
            raise ValueError(message)
        seen.add(label.name.casefold())
        labels.append(label)
    return labels


def commands(labels: Sequence[Label]) -> list[str]:
    """Write one shell command per label that creates it or brings it up to date.

    Args:
        labels: The labels to apply.

    Returns:
        The commands, each quoted for a POSIX shell.
    """
    return [
        shlex.join(
            [
                "gh",
                "label",
                "create",
                label.name,
                "--color",
                label.color,
                "--description",
                label.description,
                "--force",
            ]
        )
        for label in labels
    ]


def main(argv: Sequence[str] | None = None) -> int:
    """Print the commands for the labels file named on the command line.

    Args:
        argv: The arguments; the process's own when omitted.

    Returns:
        0 when the commands were printed, 2 when the file cannot be read.
    """
    parser = argparse.ArgumentParser(
        description="Print the gh commands that make the repository's labels match the file."
    )
    parser.add_argument(
        "path", type=Path, nargs="?", default=DEFAULT_PATH, help="the labels file, in TOML"
    )
    arguments = parser.parse_args(argv)

    try:
        labels = parse(arguments.path.read_text(encoding="utf-8"))
    except OSError as error:
        # An OSError raised without an errno has no strerror.
        sys.stderr.write(f"{arguments.path}: {error.strerror or error}\n")
        return 2
    except (UnicodeDecodeError, ValueError) as error:
        sys.stderr.write(f"{arguments.path}: {error}\n")
        return 2
    for command in commands(labels):
        sys.stdout.write(f"{command}\n")
    return 0


def _label(number: int, table: object) -> Label:
    """Read one ``[[label]]`` table."""
    if not isinstance(table, dict):
        message = f"label {number}: not a table"
        raise ValueError(message)  # noqa: TRY004 -- one kind of error for every malformed file
    fields: dict[str, str] = {}
    for field in ("name", "color", "description"):
        value = table.get(field)
        if not isinstance(value, str) or not value.strip():
            message = f"label {number}: {field} must be a non-empty text"
            raise ValueError(message)
        fields[field] = value
    if not _COLOR.fullmatch(fields["color"]):
        message = f"label {number}: color {fields['color']!r} is not six lower-case hex digits"
        raise ValueError(message)
    if len(fields["description"]) > _MAX_DESCRIPTION:
        message = f"label {number}: the description is longer than {_MAX_DESCRIPTION} characters"
        raise ValueError(message)
    return Label(**fields)


if __name__ == "__main__":
    sys.exit(main())
