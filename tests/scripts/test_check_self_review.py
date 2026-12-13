# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that records self-reviews and refuses a push without one."""

import io
import subprocess
from typing import TYPE_CHECKING

import pytest

from scripts.check_self_review import SKIP_HINT, heading_problem, main, pushed_commits

if TYPE_CHECKING:
    from pathlib import Path

HEAD = "1a2b3c4d5e6f" + "0" * 27 + "9"
OTHER = "f" * 40
ZERO = "0" * 40


def line(local_sha: str, remote_ref: str = "refs/heads/topic") -> str:
    """One line as git writes it to a pre-push hook."""
    return f"refs/heads/topic {local_sha} {remote_ref} {OTHER}"


# heading_problem


@pytest.mark.small
def test_report_whose_heading_names_head_is_accepted() -> None:
    assert heading_problem(f"## Self-review abcdef0..{HEAD[:7]}\n\nClean.\n", HEAD) is None


@pytest.mark.small
def test_report_saved_with_windows_line_endings_is_accepted() -> None:
    assert heading_problem(f"## Self-review abcdef0..{HEAD[:7]}\r\n", HEAD) is None


@pytest.mark.small
def test_report_without_the_heading_is_refused() -> None:
    problem = heading_problem("Looks good to me.\n", HEAD)
    assert problem is not None
    assert "no heading" in problem


@pytest.mark.small
def test_report_of_another_commit_is_refused() -> None:
    problem = heading_problem(f"## Self-review abcdef0..{OTHER[:7]}\n", HEAD)
    assert problem is not None
    assert f"reviews {OTHER[:7]}" in problem


@pytest.mark.small
def test_heading_with_too_short_a_commit_name_is_refused() -> None:
    # Six characters could name many commits; git abbreviates to seven at least.
    assert heading_problem(f"## Self-review abcdef0..{HEAD[:6]}\n", HEAD) is not None


# pushed_commits


@pytest.mark.small
def test_every_branch_of_a_push_is_checked() -> None:
    pushed = pushed_commits(f"{line(HEAD)}\n{line(OTHER, 'refs/heads/upper')}\n")
    assert pushed == [("refs/heads/topic", HEAD), ("refs/heads/upper", OTHER)]


@pytest.mark.small
def test_a_push_of_nothing_sends_no_commit() -> None:
    assert pushed_commits("") == []


@pytest.mark.small
def test_deleting_a_branch_needs_no_review() -> None:
    assert pushed_commits(line(ZERO)) == []


@pytest.mark.small
@pytest.mark.parametrize("remote_ref", ["refs/tags/v1.0.0", "refs/notes/commits"])
def test_pushing_a_ref_that_is_not_a_branch_needs_no_review(remote_ref: str) -> None:
    assert pushed_commits(line(HEAD, remote_ref)) == []


@pytest.mark.small
def test_sha256_object_names_are_read() -> None:
    sha256 = "a" * 64
    assert pushed_commits(f"refs/heads/topic {sha256} refs/heads/topic {'0' * 64}") == [
        ("refs/heads/topic", sha256)
    ]


@pytest.mark.small
def test_local_ref_with_a_space_is_read() -> None:
    assert pushed_commits(f"HEAD~1 extra {HEAD} refs/heads/topic {OTHER}") == [
        ("refs/heads/topic", HEAD)
    ]


@pytest.mark.small
@pytest.mark.parametrize(
    "text",
    [
        pytest.param(f"refs/heads/topic {HEAD} refs/heads/topic", id="three-fields"),
        pytest.param(f"refs/heads/topic main refs/heads/topic {OTHER}", id="not-a-sha"),
    ],
)
def test_malformed_line_is_an_error(text: str) -> None:
    with pytest.raises(ValueError, match="not a pre-push line"):
        pushed_commits(text)


# main: wiring, against a real repository


class _Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.mark.small
def test_input_from_a_terminal_is_refused() -> None:
    with pytest.raises(SystemExit) as raised:
        main(["--hook"], stdin=_Terminal())
    assert raised.value.code == 2


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """A repository with one commit, as the working directory; returns the commit."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.invalid")
    monkeypatch.chdir(tmp_path)
    for args in (["init", "-q"], ["commit", "-q", "--allow-empty", "-m", "first"]):
        subprocess.run(["git", *args], check=True)  # noqa: S603, S607 -- fixed git arguments
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],  # noqa: S607 -- git on PATH
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.mark.medium
def test_push_of_an_unreviewed_commit_is_refused(
    repo: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--hook"], stdin=io.StringIO(line(repo))) == 1
    err = capsys.readouterr().err
    assert f"no recorded self-review of {repo[:12]}" in err
    assert SKIP_HINT in err


@pytest.mark.medium
def test_push_passes_once_the_review_is_recorded(repo: str, tmp_path: Path) -> None:
    report = f"## Self-review abcdef0..{repo[:7]}\n\nCharters: rules.\n"
    assert main(["--record"], stdin=io.StringIO(report)) == 0
    assert (tmp_path / ".git" / "self-review" / f"{repo}.md").read_text() == report
    assert main(["--hook"], stdin=io.StringIO(line(repo))) == 0


@pytest.mark.medium
def test_a_review_of_another_commit_is_not_recorded(
    repo: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--record"], stdin=io.StringIO(f"## Self-review abcdef0..{OTHER[:7]}\n")) == 1
    assert "review the commit you will push" in capsys.readouterr().err
    assert not (tmp_path / ".git" / "self-review" / f"{repo}.md").exists()


@pytest.mark.medium
def test_one_unreviewed_branch_refuses_the_whole_push(repo: str) -> None:
    main(["--record"], stdin=io.StringIO(f"## Self-review abcdef0..{repo[:7]}\n"))
    pushed = f"{line(repo)}\n{line(OTHER, 'refs/heads/upper')}\n"
    assert main(["--hook"], stdin=io.StringIO(pushed)) == 1


@pytest.mark.small
def test_malformed_hook_input_refuses_the_push(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--hook"], stdin=io.StringIO("garbage\n")) == 1
    assert "not a pre-push line" in capsys.readouterr().err


@pytest.fixture
def outside_a_repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A working directory that is in no git repository."""
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    monkeypatch.chdir(tmp_path)


@pytest.mark.medium
@pytest.mark.usefixtures("outside_a_repository")
@pytest.mark.parametrize(
    ("argv", "given"),
    [
        pytest.param(["--hook"], line(HEAD), id="hook"),
        pytest.param(["--record"], f"## Self-review abcdef0..{HEAD[:7]}\n", id="record"),
    ],
)
def test_a_failing_git_command_is_reported_in_one_line(
    argv: list[str], given: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(argv, stdin=io.StringIO(given)) == 1
    err = capsys.readouterr().err
    assert err.startswith("self-review: git rev-parse")
    assert err.count("\n") == 1


@pytest.mark.medium
def test_git_missing_from_path_is_reported_in_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    assert main(["--hook"], stdin=io.StringIO(line(HEAD))) == 1
    err = capsys.readouterr().err
    assert err.startswith("self-review: ")
    assert err.count("\n") == 1
