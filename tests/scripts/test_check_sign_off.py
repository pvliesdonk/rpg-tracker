# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that checks every commit is signed off by its author."""

import subprocess
from typing import TYPE_CHECKING

import pytest

from scripts.check_sign_off import Commit, check_commit, main, parse_log, read_commits

if TYPE_CHECKING:
    from pathlib import Path

PERSON = ("Ada Lovelace", "ada@example.org")
AUTHOR = "Ada Lovelace <ada@example.org>"
RENOVATE = ("renovate[bot]", "29139614+renovate[bot]@users.noreply.github.com")


def _commit(author: tuple[str, str], message: str) -> Commit:
    return Commit("0123456789abcdef", author[0], author[1], message)


@pytest.mark.small
@pytest.mark.parametrize(
    "message",
    [
        "fix: round down\n\nSigned-off-by: Ada Lovelace <ada@example.org>\n",
        "fix: round down\n\nsigned-off-by: Ada Lovelace <ADA@example.org>\n",
        (
            "fix: round down\n\nSigned-off-by: Someone Else <else@example.org>\n"
            "Signed-off-by: Ada L. <ada@example.org>\n"
        ),
    ],
    ids=["exact", "case-of-key-and-address", "one-of-several"],
)
def test_a_sign_off_with_the_authors_address_passes(message: str) -> None:
    assert check_commit(_commit(PERSON, message)) is None


@pytest.mark.small
def test_a_commit_without_a_sign_off_fails() -> None:
    problem = check_commit(_commit(PERSON, "fix: round down\n"))

    assert problem == f"0123456789ab by {AUTHOR} has no Signed-off-by line."


@pytest.mark.small
def test_a_sign_off_by_someone_else_fails() -> None:
    message = "fix: round down\n\nSigned-off-by: Someone Else <else@example.org>\n"

    problem = check_commit(_commit(PERSON, message))

    assert problem == f"0123456789ab by {AUTHOR} is not signed off by its author."


@pytest.mark.small
@pytest.mark.parametrize(
    "sign_off",
    [
        "renovate[bot] <29139614+renovate[bot]@users.noreply.github.com>",
        "renovate[bot] <bot@renovateapp.com>",
    ],
    ids=["recorded-address", "other-address"],
)
def test_a_bots_sign_off_passes_by_its_name_whatever_the_address(sign_off: str) -> None:
    message = f"chore(deps): update vite\n\nSigned-off-by: {sign_off}\n"

    assert check_commit(_commit(RENOVATE, message)) is None


@pytest.mark.small
def test_a_person_is_not_matched_by_name_alone() -> None:
    message = "fix: round down\n\nSigned-off-by: Ada Lovelace <other@example.org>\n"

    assert check_commit(_commit(PERSON, message)) is not None


@pytest.mark.small
def test_the_log_is_split_into_commits_with_their_whole_message() -> None:
    log = (
        "aaa\x1fAda\x1fada@example.org\x1ffix: one\n\nbody\n\x1e\n"
        "bbb\x1frenovate[bot]\x1fbot@example.org\x1fchore: two\n\x1e\n"
    )

    assert parse_log(log) == [
        Commit("aaa", "Ada", "ada@example.org", "fix: one\n\nbody"),
        Commit("bbb", "renovate[bot]", "bot@example.org", "chore: two"),
    ]


@pytest.mark.small
def test_main_fails_and_names_each_unsigned_commit(capsys: pytest.CaptureFixture[str]) -> None:
    signed = _commit(PERSON, "fix: a\n\nSigned-off-by: Ada Lovelace <ada@example.org>\n")
    unsigned = _commit(PERSON, "fix: b\n")

    status = main(["origin/main..HEAD"], read=lambda _: [signed, unsigned])

    out, err = capsys.readouterr()
    assert status == 1
    assert out == f"::error title=Sign-off::0123456789ab by {AUTHOR} has no Signed-off-by line.\n"
    assert "git commit -s" in err


@pytest.mark.small
def test_main_passes_when_every_commit_is_signed_off(capsys: pytest.CaptureFixture[str]) -> None:
    signed = _commit(PERSON, "fix: a\n\nSigned-off-by: Ada Lovelace <ada@example.org>\n")

    assert main(["origin/main..HEAD"], read=lambda _: [signed]) == 0
    assert "1 checked" in capsys.readouterr().out


@pytest.mark.small
def test_a_sign_off_must_name_its_signer_on_one_line() -> None:
    message = "fix: round down\n\nSigned-off-by:\n<ada@example.org>\n"

    assert check_commit(_commit(PERSON, message)) is not None


@pytest.mark.small
def test_main_reports_a_range_git_cannot_read(capsys: pytest.CaptureFixture[str]) -> None:
    def unreadable(commit_range: str) -> list[Commit]:
        raise subprocess.CalledProcessError(128, ["git", "log", commit_range], stderr="bad range\n")

    assert main(["nowhere..HEAD"], read=unreadable) == 2
    err = capsys.readouterr().err
    assert err == "git could not list the commits of nowhere..HEAD:\nbad range\n"


@pytest.mark.small
def test_main_wants_exactly_one_range() -> None:
    assert main([], read=lambda _: []) == 2


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(  # noqa: S603 -- git with fixed arguments in a temporary repository
        ["git", "-C", str(repo), *args],  # noqa: S607 -- git from PATH
        check=True,
        capture_output=True,
        text=True,
        env={
            "GIT_AUTHOR_NAME": PERSON[0],
            "GIT_AUTHOR_EMAIL": PERSON[1],
            "GIT_COMMITTER_NAME": PERSON[0],
            "GIT_COMMITTER_EMAIL": PERSON[1],
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
            "PATH": "/usr/bin:/bin",
        },
    ).stdout.strip()


@pytest.mark.medium
def test_git_gives_the_range_without_its_merges(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "commit", "-q", "--allow-empty", "-m", "chore: base")
    _git(tmp_path, "switch", "-q", "-c", "work")
    _git(tmp_path, "commit", "-q", "--allow-empty", "-s", "-m", "fix: signed")
    _git(tmp_path, "commit", "-q", "--allow-empty", "-m", "fix: unsigned")
    _git(tmp_path, "switch", "-q", "main")
    _git(tmp_path, "commit", "-q", "--allow-empty", "-m", "chore: later on main")
    _git(tmp_path, "switch", "-q", "work")
    _git(tmp_path, "merge", "-q", "--no-edit", "main")
    monkeypatch.chdir(tmp_path)

    commits = read_commits("main..work")

    assert [c.message.splitlines()[0] for c in commits] == ["fix: unsigned", "fix: signed"]
    assert [check_commit(c) is None for c in commits] == [False, True]
