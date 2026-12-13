# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Report where the repository's live protection differs from its files.

The files are ``.github/repository-settings.json`` and the rulesets in
``.github/rulesets/``. The live state is what GitHub's API returns for them,
saved to two files by the workflow that applies them (``protection.yml``):
the repository, and a JSON array of every repository-level ruleset, each as
fetched by its id.

GitHub adds fields of its own to what it returns (ids, links, timestamps,
defaults of parameters a file leaves out), so a value matches when every key
the file sets has the same value live; a key the file leaves out is not
compared. Lists are compared without regard to order, and must hold the same
number of items: an extra rule, bypass actor or required check set by hand is
a difference. A live ruleset that no file names is a difference too.

Usage::

    python -m scripts.check_protection --live-settings repo.json --live-rulesets rulesets.json
"""

import argparse
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

type Json = bool | int | float | str | list[Json] | dict[str, Json] | None

_SETTINGS = Path(".github/repository-settings.json")
_RULESETS = Path(".github/rulesets")


def differences(expected: Json, live: Json, where: str) -> list[str]:
    """Compare one value from a file with its live counterpart.

    Args:
        expected: The value as the file sets it.
        live: The value as GitHub returns it.
        where: The value's place, used in the messages.

    Returns:
        One message per difference; an empty list when they match.
    """
    if isinstance(expected, dict):
        if not isinstance(live, dict):
            return [f"{where}: expected an object, found {json.dumps(live)}"]
        found: list[str] = []
        for key, value in expected.items():
            if key not in live:
                found.append(f"{where}.{key}: missing, expected {json.dumps(value)}")
            else:
                found.extend(differences(value, live[key], f"{where}.{key}"))
        return found
    if isinstance(expected, list):
        if not isinstance(live, list):
            return [f"{where}: expected a list, found {json.dumps(live)}"]
        return _list_differences(expected, live, where)
    if expected != live or type(expected) is not type(live):
        return [f"{where}: expected {json.dumps(expected)}, found {json.dumps(live)}"]
    return []


def evaluate(
    settings: Json,
    rulesets: Sequence[Json],
    live_settings: Json,
    live_rulesets: Json,
) -> list[str]:
    """Compare the settings and rulesets from the files with the live ones.

    Args:
        settings: The repository settings file.
        rulesets: The ruleset files.
        live_settings: The repository, as GitHub returns it.
        live_rulesets: Every repository-level ruleset, as GitHub returns each.

    Returns:
        One message per difference; an empty list when the live state matches.

    Raises:
        TypeError: If the live rulesets are not a list, or a ruleset has no name.
        ValueError: If two rulesets share a name.
    """
    found = differences(settings, live_settings, "settings")
    expected = _by_name(rulesets, "file")
    if not isinstance(live_rulesets, list):
        message = "the live rulesets are not a list"
        raise TypeError(message)
    live = _by_name(live_rulesets, "live")
    for name, ruleset in expected.items():
        if name not in live:
            found.append(f"ruleset {name}: not applied")
        else:
            found.extend(differences(ruleset, live[name], f"ruleset {name}"))
    unnamed = sorted(live.keys() - expected.keys())
    found.extend(f"ruleset {name}: live, but no file names it" for name in unnamed)
    return found


def main(argv: Sequence[str] | None = None) -> int:
    """Compare the files with the live state named on the command line.

    Args:
        argv: The arguments; the process's own when omitted.

    Returns:
        0 when the live state matches the files, 1 when it differs, 2 when a
        file cannot be read.
    """
    parser = argparse.ArgumentParser(description="Compare live protection with its files.")
    parser.add_argument("--live-settings", type=Path, required=True, help="GET /repos/{repo}")
    parser.add_argument(
        "--live-rulesets", type=Path, required=True, help="array of GET /repos/{repo}/rulesets/{id}"
    )
    parser.add_argument("--settings", type=Path, default=_SETTINGS, help="the settings file")
    parser.add_argument("--rulesets", type=Path, default=_RULESETS, help="the rulesets directory")
    arguments = parser.parse_args(argv)

    try:
        settings = _read(arguments.settings)
        rulesets = [_read(path) for path in sorted(arguments.rulesets.glob("*.json"))]
        live_settings = _read(arguments.live_settings)
        live_rulesets = _read(arguments.live_rulesets)
        found = evaluate(settings, rulesets, live_settings, live_rulesets)
    except (TypeError, ValueError) as error:
        sys.stderr.write(f"{error}\n")
        return 2
    for message in found:
        sys.stderr.write(f"{message}\n")
    if not found:
        sys.stdout.write(f"The live settings and {len(rulesets)} ruleset(s) match the files.\n")
    return 1 if found else 0


def _list_differences(expected: list[Json], live: list[Json], where: str) -> list[str]:
    """Match each expected item with a distinct live item, in any order.

    A rule that no live item matches is compared with the one live rule of
    its type, when there is one, so that the message names the field.
    """
    if len(expected) != len(live):
        return [f"{where}: expected {json.dumps(expected)}, found {json.dumps(live)}"]
    unmatched = list(live)
    found: list[str] = []
    for item in expected:
        match = next((other for other in unmatched if not differences(item, other, where)), None)
        if match is not None:
            unmatched.remove(match)
            continue
        kind = _rule_type(item)
        same_kind = [other for other in unmatched if kind is not None and _rule_type(other) == kind]
        if len(same_kind) == 1:
            found.extend(differences(item, same_kind[0], f"{where}[{kind}]"))
            unmatched.remove(same_kind[0])
        else:
            found.append(f"{where}: no live item matches {json.dumps(item)}")
    return found


def _rule_type(value: Json) -> Json:
    """The type of a ruleset's rule; None for any other value."""
    return value.get("type") if isinstance(value, dict) else None


def _by_name(rulesets: Sequence[Json], source: str) -> dict[str, Json]:
    """Index rulesets by name, the key the workflow applies them by."""
    named: dict[str, Json] = {}
    for ruleset in rulesets:
        name = ruleset.get("name") if isinstance(ruleset, dict) else None
        if not isinstance(name, str):
            message = f"a {source} ruleset has no name"
            raise TypeError(message)
        if name in named:
            message = f"two {source} rulesets are named {name}"
            raise ValueError(message)
        named[name] = ruleset
    return named


def _read(path: Path) -> Json:
    """Read one JSON file; every way it can fail becomes a ValueError naming it."""
    try:
        value: Json = json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        message = f"{path}: {error.strerror}"
        raise ValueError(message) from error
    except ValueError as error:  # also UnicodeDecodeError and JSONDecodeError
        message = f"{path}: not JSON: {error}"
        raise ValueError(message) from error
    return value


if __name__ == "__main__":
    sys.exit(main())
