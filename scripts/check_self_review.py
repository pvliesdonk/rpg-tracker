# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Require a recorded self-review of every commit a push sends.

The ``self-reviewing`` skill ends by recording its findings report for
``HEAD``, the commit it reviewed (``--record``, report on stdin). The
pre-push hook (``lefthook.yml`` runs ``--hook`` from ``.lefthook/pre-push/``)
then refuses a push when the tip commit of a branch it sends has no record.

A record holds the report, and the report's heading names the commit it
reviewed, so neither an empty file nor a report of an earlier commit passes.
Records are keyed by commit, so any commit after the review needs a new one.
They live in the git common directory, outside the work tree and shared by
every worktree of the clone.

The hook reads the lines git gives a pre-push hook on stdin, one per ref, and
checks every one: a ``gh stack push`` that sends several branches at once has
each of them checked. A deleted branch, and a ref that is not a branch (a
tag, a note), pass.

Usage::

    uv run python -m scripts.check_self_review --record < report.md
    uv run python -m scripts.check_self_review --hook   # from the pre-push hook
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import TextIO

SKIP_HINT = "LEFTHOOK_EXCLUDE=self-review git push"
# A heading such as "## Self-review 1a2b3c4..5d6e7f8": the range reviewed.
_HEADING = re.compile(
    r"^## Self-review (?P<base>[0-9a-f]{7,64})\.\.(?P<head>[0-9a-f]{7,64})[ \t\r]*$",
    re.MULTILINE,
)
_SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_ZERO = re.compile(r"0{40}|0{64}")
_FIELDS = 4


def heading_problem(report: str, head: str) -> str | None:
    """Say why ``report`` cannot be the review of commit ``head``, or ``None``."""
    match = _HEADING.search(report)
    if match is None:
        return (
            "the report has no heading '## Self-review <base>..<head>'; pipe in "
            "the findings block the self-reviewing skill produces"
        )
    if not head.startswith(match["head"]):
        return (
            f"the report reviews {match['head']}, but HEAD is {head[:12]}; "
            "review the commit you will push"
        )
    return None


def pushed_commits(pre_push_input: str) -> list[tuple[str, str]]:
    """The ``(remote ref, commit)`` pairs a push sends that need a review.

    ``pre_push_input`` is what git writes to a pre-push hook's stdin: one
    line per ref, ``<local ref> <local sha> <remote ref> <remote sha>``.
    A deleted ref (local sha all zeros) and a ref that is not a branch need
    none.

    Raises:
        ValueError: a line is not in that form.
    """
    commits: list[tuple[str, str]] = []
    for line in pre_push_input.splitlines():
        # The local ref is what the user typed and may hold a space.
        fields = line.rsplit(maxsplit=3)
        if len(fields) != _FIELDS or not all(_SHA.fullmatch(f) for f in fields[1::2]):
            message = f"not a pre-push line: {line!r}"
            raise ValueError(message)
        _, local_sha, remote_ref, _ = fields
        if _ZERO.fullmatch(local_sha) or not remote_ref.startswith("refs/heads/"):
            continue
        commits.append((remote_ref, local_sha))
    return commits


def _git(*args: str) -> str:
    return subprocess.run(  # noqa: S603 -- fixed git arguments, no shell
        ["git", *args],  # noqa: S607 -- git is found on PATH, as by every hook
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def record_path(sha: str) -> Path:
    """Where the review of commit ``sha`` is recorded."""
    common = Path(_git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common / "self-review" / f"{sha}.md"


def record(report: str) -> int:
    """Record ``report`` as the review of ``HEAD``."""
    head = _git("rev-parse", "--verify", "HEAD^{commit}")
    problem = heading_problem(report, head)
    if problem is not None:
        sys.stderr.write(f"self-review: {problem}.\n")
        return 1
    path = record_path(head)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    sys.stdout.write(f"self-review: recorded the review of {head[:12]}\n")
    return 0


def check(pre_push_input: str) -> int:
    """Refuse a push when a commit it sends has no recorded review."""
    try:
        commits = pushed_commits(pre_push_input)
    except ValueError as error:
        sys.stderr.write(f"self-review: {error}\n")
        return 1
    missing = [(ref, sha) for ref, sha in commits if not record_path(sha).is_file()]
    for ref, sha in missing:
        sys.stderr.write(
            f"self-review: no recorded self-review of {sha[:12]}, "
            f"the commit this push sends to {ref}.\n"
        )
    if missing:
        sys.stderr.write(
            "Run the self-reviewing skill on the branch's whole diff against its "
            "base. Once every finding is fixed or tracked in an issue (or argued "
            "in the description and accepted by a fresh reviewer) and committed, "
            "it records the review of that commit, and the push passes.\n"
            "Pushing without a record (the skill says when that is right): "
            f"{SKIP_HINT}\n"
        )
        return 1
    return 0


def main(argv: list[str] | None = None, stdin: TextIO = sys.stdin) -> int:
    """Run the script; ``stdin`` is a parameter so that a test can give it."""
    parser = argparse.ArgumentParser(
        description="Require a recorded self-review of every pushed commit."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--hook",
        action="store_true",
        help="check the refs git gives a pre-push hook on stdin",
    )
    mode.add_argument(
        "--record",
        action="store_true",
        help="record the findings report on stdin as the review of HEAD",
    )
    args = parser.parse_args(argv)
    if stdin.isatty():
        parser.error("reads its input on stdin; pipe it in")
    try:
        if args.record:
            return record(stdin.read())
        return check(stdin.read())
    except subprocess.CalledProcessError as error:
        # Outside a repository, say: one line, not a traceback.
        command = " ".join(error.cmd[:2])
        reason = (error.stderr or "").strip().splitlines()
        sys.stderr.write(
            f"self-review: {command} failed: {reason[0] if reason else error.returncode}\n"
        )
        return 1
    except OSError as error:
        # git not on PATH, or a record that cannot be written.
        sys.stderr.write(f"self-review: {error}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
