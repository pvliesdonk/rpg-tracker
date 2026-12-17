# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Check that every commit in a range is signed off by its author.

A sign-off is a ``Signed-off-by: Name <address>`` line in the commit message
(the Developer Certificate of Origin; ``git commit -s`` writes it). A commit
passes when one of its sign-offs gives the author's address. A bot's commit
passes when a sign-off gives the bot's name, whatever the address: GitHub
records the author of a commit made through its API, and Renovate writes its
sign-off as fixed text, so the two addresses may be written differently (#138).

Merge commits are skipped. GitHub's "Update branch" writes one with no
sign-off, and with the up-to-date rule on ``main`` that happens often; the
commits it brings in are already on ``main``. Pull requests are
squash-merged, and GitHub carries the commits' sign-offs into the squash
commit on ``main`` (docs/design/reference/github-squash-sign-off.md).

Usage: ``python -m scripts.check_sign_off origin/main..HEAD``
"""

import re
import subprocess
import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

# Fields within a commit and commits within the log, as `git log` writes them
# with the format below: characters no name, address or message holds.
_FIELD = "\x1f"
_RECORD = "\x1e"
_FORMAT = f"--format=%H{_FIELD}%an{_FIELD}%ae{_FIELD}%B{_RECORD}"

# A sign-off line. The key is matched without regard to case, as the DCO app
# does; the name and the address are what git writes, on the same line.
_SIGN_OFF = re.compile(
    r"^signed-off-by:[ \t]*(?P<name>.*?)[ \t]*<(?P<address>[^<>]*)>[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)

_HOW_TO_FIX = (
    "Sign off with your own name and address: 'git commit -s', or for earlier\n"
    "commits 'git rebase --signoff origin/main', then push with --force-with-lease."
)


@dataclass(frozen=True)
class Commit:
    """One commit, as far as a sign-off is concerned."""

    sha: str
    author_name: str
    author_address: str
    message: str


def parse_log(log: str) -> list[Commit]:
    """Return the commits in the output of ``git log`` with this module's format."""
    commits = []
    for record in log.split(_RECORD):
        if not record.strip():
            continue
        sha, name, address, message = record.strip("\n").split(_FIELD, 3)
        commits.append(Commit(sha, name, address, message))
    return commits


def check_commit(commit: Commit) -> str | None:
    """Return what is wrong with a commit's sign-off, or None when it has one."""
    sign_offs = [(m["name"], m["address"]) for m in _SIGN_OFF.finditer(commit.message)]
    author = f"{commit.author_name} <{commit.author_address}>"
    if not sign_offs:
        return f"{commit.sha[:12]} by {author} has no Signed-off-by line."
    if any(address.casefold() == commit.author_address.casefold() for _, address in sign_offs):
        return None
    if commit.author_name.endswith("[bot]") and any(
        name.casefold() == commit.author_name.casefold() for name, _ in sign_offs
    ):
        return None
    return f"{commit.sha[:12]} by {author} is not signed off by its author."


def read_commits(commit_range: str) -> list[Commit]:
    """Return the commits of a range that are not merges, by running git."""
    log = subprocess.run(  # noqa: S603 -- git with a fixed argument list; the range is one argument
        ["git", "log", "--no-merges", _FORMAT, commit_range],  # noqa: S607 -- git from PATH, as make runs it
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return parse_log(log)


def main(argv: Sequence[str], read: Callable[[str], list[Commit]] = read_commits) -> int:
    """Check the commits of the one range given; return the exit status."""
    if len(argv) != 1:
        sys.stderr.write("usage: python -m scripts.check_sign_off RANGE\n")
        return 2
    try:
        commits = read(argv[0])
    except subprocess.CalledProcessError as error:
        sys.stderr.write(f"git could not list the commits of {argv[0]}:\n{error.stderr}")
        return 2
    problems = [p for p in map(check_commit, commits) if p is not None]
    if not problems:
        sys.stdout.write(f"Every commit is signed off by its author ({len(commits)} checked).\n")
        return 0
    for problem in problems:
        sys.stderr.write(f"{problem}\n")
        sys.stdout.write(f"::error title=Sign-off::{problem}\n")
    sys.stderr.write(f"{_HOW_TO_FIX}\n")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
