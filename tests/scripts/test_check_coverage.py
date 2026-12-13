# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that holds the statement and branch coverage floors."""

from typing import TYPE_CHECKING

import pytest

from scripts.check_coverage import evaluate, main

if TYPE_CHECKING:
    from pathlib import Path

FLOORS = ["--min-lines", "90", "--min-branches", "80"]


def report(lines: str, branches: str = "10/10") -> str:
    """Build the root element of a coverage.py XML report, the only part the script reads.

    Each argument is "covered/valid". The rates are written as coverage.py
    writes them, rounded to four significant digits, so a test can show that
    the script does not rely on them.
    """
    lines_covered, lines_valid = lines.split("/")
    branches_covered, branches_valid = branches.split("/")
    return (
        f'<coverage lines-valid="{lines_valid}" lines-covered="{lines_covered}" '
        f'line-rate="{_rate(lines_covered, lines_valid)}" '
        f'branches-valid="{branches_valid}" branches-covered="{branches_covered}" '
        f'branch-rate="{_rate(branches_covered, branches_valid)}"/>'
    )


def _rate(covered: str, valid: str) -> str:
    try:
        return f"{int(covered) / int(valid):.4g}"
    except ValueError, ZeroDivisionError:
        return "0"


@pytest.mark.small
def test_both_floors_met_exactly_reports_nothing() -> None:
    assert evaluate(report("90/100", "80/100"), min_lines=90, min_branches=80) == []


@pytest.mark.small
def test_statement_floor_missed_is_named() -> None:
    assert evaluate(report("899/1000"), min_lines=90, min_branches=80) == [
        "statements: 89.9% is below the floor of 90%"
    ]


@pytest.mark.small
def test_branch_floor_missed_is_named() -> None:
    assert evaluate(report("10/10", "75/100"), min_lines=90, min_branches=80) == [
        "branches: 75.0% is below the floor of 80%"
    ]


@pytest.mark.small
def test_a_figure_the_report_rounds_up_to_the_floor_still_misses_it() -> None:
    # 89996 of 100000 is written as line-rate="0.9"; the counts say 89.996%.
    text = report("89996/100000")
    assert 'line-rate="0.9"' in text
    assert evaluate(text, min_lines=90, min_branches=80) == [
        "statements: 89.9% is below the floor of 90%"
    ]


@pytest.mark.small
def test_a_report_without_branches_meets_the_branch_floor() -> None:
    assert evaluate(report("10/10", "0/0"), min_lines=90, min_branches=80) == []


@pytest.mark.small
def test_a_report_without_statements_meets_the_statement_floor() -> None:
    assert evaluate(report("0/0", "0/0"), min_lines=90, min_branches=80) == []


@pytest.mark.small
@pytest.mark.parametrize(
    "text",
    [
        pytest.param("<html/>", id="another-document"),
        pytest.param("not xml", id="not-xml"),
        pytest.param("<coverage/>", id="counts-missing"),
        pytest.param(report("many/100"), id="count-not-a-number"),
        pytest.param(report("-1/100"), id="count-negative"),
        pytest.param(report("101/100"), id="more-covered-than-there-is"),
    ],
)
def test_text_that_is_not_a_coverage_report_is_refused(text: str) -> None:
    with pytest.raises(ValueError, match="not a coverage report"):
        evaluate(text, min_lines=90, min_branches=80)


@pytest.mark.medium  # the file on disk is the behaviour: main() reads a path
def test_main_exits_nonzero_and_prints_each_missed_floor(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "coverage.xml"
    path.write_text(report("5/10", "5/10"))
    assert main([str(path), *FLOORS]) == 1
    assert capsys.readouterr().err.splitlines() == [
        "statements: 50.0% is below the floor of 90%",
        "branches: 50.0% is below the floor of 80%",
    ]


@pytest.mark.medium
def test_main_exits_zero_and_is_silent_when_both_floors_hold(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "coverage.xml"
    path.write_text(report("95/100", "85/100"))
    assert main([str(path), *FLOORS]) == 0
    assert capsys.readouterr().err == ""


@pytest.mark.medium
def test_main_reports_an_unreadable_report_in_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "coverage.xml"
    path.write_text("not xml")
    assert main([str(path), *FLOORS]) == 2
    printed = capsys.readouterr().err
    assert printed.startswith(f"{path}: not a coverage report: ")
    assert printed.count("\n") == 1


@pytest.mark.medium
def test_main_reports_a_file_that_is_not_text_in_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "coverage.xml"
    path.write_bytes(b"\xff\xfe\x00binary")
    assert main([str(path), *FLOORS]) == 2
    printed = capsys.readouterr().err
    assert printed.startswith(f"{path}: not a coverage report: ")
    assert printed.count("\n") == 1


@pytest.mark.medium
def test_main_reports_a_missing_report_in_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "absent.xml"
    assert main([str(path), *FLOORS]) == 2
    printed = capsys.readouterr().err
    assert printed.startswith(f"{path}: ")
    assert "No such file" in printed
    assert printed.count("\n") == 1


@pytest.mark.small
@pytest.mark.parametrize("floor", ["nan", "inf", "ninety"])
def test_main_refuses_a_floor_that_is_not_a_finite_number(
    floor: str, capsys: pytest.CaptureFixture[str]
) -> None:
    # argparse reports a bad argument itself: usage on stderr and exit code 2.
    with pytest.raises(SystemExit) as stopped:
        main(["coverage.xml", "--min-lines", floor, "--min-branches", "80"])
    assert stopped.value.code == 2
    assert "--min-lines" in capsys.readouterr().err
