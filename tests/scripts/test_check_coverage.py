# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that holds the statement and branch coverage floors."""

from typing import TYPE_CHECKING

import pytest

from scripts.check_coverage import evaluate, main

if TYPE_CHECKING:
    from pathlib import Path

FLOORS = ["--min-lines", "90", "--min-branches", "80"]


def report(line_rate: str, branch_rate: str, branches_valid: str = "10") -> str:
    """Build the root element of a coverage.py XML report, the only part the script reads."""
    return (
        f'<coverage line-rate="{line_rate}" branch-rate="{branch_rate}" '
        f'branches-valid="{branches_valid}"/>'
    )


@pytest.mark.small
def test_both_floors_met_reports_nothing() -> None:
    assert evaluate(report("0.90", "0.80"), min_lines=90, min_branches=80) == []


@pytest.mark.small
def test_statement_floor_missed_is_named() -> None:
    assert evaluate(report("0.899", "1"), min_lines=90, min_branches=80) == [
        "statements: 89.9% is below the floor of 90%"
    ]


@pytest.mark.small
def test_branch_floor_missed_is_named() -> None:
    assert evaluate(report("1", "0.75"), min_lines=90, min_branches=80) == [
        "branches: 75.0% is below the floor of 80%"
    ]


@pytest.mark.small
def test_a_figure_just_under_the_floor_is_not_shown_rounded_up_to_it() -> None:
    assert evaluate(report("0.8999", "1"), min_lines=90, min_branches=80) == [
        "statements: 89.9% is below the floor of 90%"
    ]


@pytest.mark.small
def test_a_report_without_branches_meets_the_branch_floor() -> None:
    assert evaluate(report("1", "0", branches_valid="0"), min_lines=90, min_branches=80) == []


@pytest.mark.small
@pytest.mark.parametrize(
    "text",
    [
        pytest.param("<html/>", id="another-document"),
        pytest.param("not xml", id="not-xml"),
        pytest.param("<coverage/>", id="figures-missing"),
        pytest.param(report("high", "1"), id="figure-not-a-number"),
        pytest.param(report("nan", "1"), id="figure-not-finite"),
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
    path.write_text(report("0.5", "0.5"))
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
    path.write_text(report("0.95", "0.85"))
    assert main([str(path), *FLOORS]) == 0
    assert capsys.readouterr().err == ""


@pytest.mark.medium
def test_main_reports_an_unreadable_report_in_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "coverage.xml"
    path.write_text("not xml")
    assert main([str(path), *FLOORS]) == 2
    assert capsys.readouterr().err.count("\n") == 1


@pytest.mark.medium
def test_main_reports_a_missing_report_in_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([str(tmp_path / "absent.xml"), *FLOORS]) == 2
    assert capsys.readouterr().err.count("\n") == 1
