# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that checks a pull-request title."""

import re
from pathlib import Path

import pytest

from scripts.check_pr_title import ALLOWED_TYPES, check_title, main

AGENTS_MD = Path(__file__).parents[2] / "AGENTS.md"


@pytest.mark.small
@pytest.mark.parametrize(
    "title",
    [
        "feat: add the purse",
        "fix(client): round copper down",
        "refactor(api)!: rename the party route",
    ],
    ids=["plain", "scope", "breaking"],
)
def test_conventional_subject_passes(title: str) -> None:
    assert check_title(title) is None


@pytest.mark.small
@pytest.mark.parametrize(
    "title",
    [
        "Add the purse",
        "feat:add the purse",
        "feat: ",
        "feat(): add the purse",
        " feat: add the purse",
        "feat: add the purse\n",
        "",
    ],
    ids=[
        "no-type",
        "no-space",
        "no-subject",
        "empty-scope",
        "leading-space",
        "trailing-newline",
        "empty",
    ],
)
def test_title_of_another_shape_is_refused(title: str) -> None:
    problem = check_title(title)
    assert problem is not None
    assert problem.startswith(f"The title {title!r} is not a Conventional Commit subject.")


@pytest.mark.small
@pytest.mark.parametrize("commit_type", ["perf", "Feat"], ids=["unlisted", "capitalised"])
def test_type_outside_the_list_is_refused(commit_type: str) -> None:
    problem = check_title(f"{commit_type}: speed up the ledger")
    assert problem is not None
    assert problem.startswith(f"The title's type {commit_type!r} is not one this project uses.")


@pytest.mark.medium
def test_types_are_the_ones_agents_md_lists() -> None:
    conventions = AGENTS_MD.read_text(encoding="utf-8")
    line = next(line for line in conventions.splitlines() if "Conventional Commits" in line)
    assert set(re.findall(r"`(\w+):`", line)) == set(ALLOWED_TYPES)


@pytest.mark.small
def test_main_passes_a_conforming_title(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["docs: explain the purse"]) == 0
    assert "docs: explain the purse" in capsys.readouterr().out


@pytest.mark.small
def test_main_fails_with_an_annotation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["Update things"]) == 1
    captured = capsys.readouterr()
    assert captured.out.startswith("::error title=Pull-request title::The title 'Update things'")
    assert "Retitle the pull request" in captured.err


@pytest.mark.small
@pytest.mark.parametrize("argv", [[], ["feat: a", "fix: b"]], ids=["none", "two"])
def test_main_wants_exactly_one_title(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert main(argv) == 2
    assert capsys.readouterr().err.startswith("usage:")
