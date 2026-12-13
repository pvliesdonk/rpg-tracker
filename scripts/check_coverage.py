# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Hold the statement and branch coverage floors separately.

coverage.py's own ``fail_under`` is one figure for statements and branches
combined, so a well-covered body of statements can hide untested branches.
This script reads the XML report and checks each figure against its own floor.

Usage: ``python -m scripts.check_coverage coverage.xml --min-lines 90 --min-branches 80``
"""

import argparse
import sys
from decimal import ROUND_DOWN, Decimal, InvalidOperation
from pathlib import Path
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET

if TYPE_CHECKING:
    from collections.abc import Sequence

_TENTH = Decimal("0.1")


def evaluate(report_xml: str, *, min_lines: float, min_branches: float) -> list[str]:
    """Compare a coverage.py XML report with the two floors.

    Args:
        report_xml: The text of the report.
        min_lines: The statement floor, as a percentage.
        min_branches: The branch floor, as a percentage.

    Returns:
        One message per floor missed; an empty list when both hold. A report
        that measured no branches meets the branch floor.

    Raises:
        ValueError: If the text is not a coverage.py XML report.
    """
    try:
        # The report is written by coverage.py in this same run, not received
        # from anyone, so the standard parser's weakness to hostile XML is moot.
        root = ET.fromstring(report_xml)  # noqa: S314
    except ET.ParseError as error:
        message = f"not a coverage report: {error}"
        raise ValueError(message) from error
    if root.tag != "coverage":
        message = f"not a coverage report: the root element is <{root.tag}>"
        raise ValueError(message)

    missed = []
    statements = _percentage(root, "line-rate")
    if statements < _as_decimal(min_lines):
        missed.append(_missed("statements", statements, min_lines))
    if root.get("branches-valid") != "0":
        branches = _percentage(root, "branch-rate")
        if branches < _as_decimal(min_branches):
            missed.append(_missed("branches", branches, min_branches))
    return missed


def main(argv: Sequence[str] | None = None) -> int:
    """Check the report named on the command line.

    Args:
        argv: The arguments; the process's own when omitted.

    Returns:
        0 when both floors hold, 1 when one is missed, 2 when the report
        cannot be read.
    """
    parser = argparse.ArgumentParser(description="Hold the statement and branch coverage floors.")
    parser.add_argument("path", type=Path, help="the coverage.py XML report")
    parser.add_argument("--min-lines", type=float, required=True, help="statement floor, in %%")
    parser.add_argument("--min-branches", type=float, required=True, help="branch floor, in %%")
    arguments = parser.parse_args(argv)

    try:
        missed = evaluate(
            arguments.path.read_text(encoding="utf-8"),
            min_lines=arguments.min_lines,
            min_branches=arguments.min_branches,
        )
    except (OSError, ValueError) as error:
        sys.stderr.write(f"{arguments.path}: {error}\n")
        return 2
    for message in missed:
        sys.stderr.write(f"{message}\n")
    return 1 if missed else 0


def _percentage(root: ET.Element, attribute: str) -> Decimal:
    """Read a rate between 0 and 1 from the root element, as a percentage."""
    value = root.get(attribute)
    if value is None:
        message = f"not a coverage report: the root element has no {attribute}"
        raise ValueError(message)
    try:
        rate = Decimal(value)
    except InvalidOperation as error:
        message = f"not a coverage report: {attribute} is {value!r}"
        raise ValueError(message) from error
    if not rate.is_finite():
        message = f"not a coverage report: {attribute} is {value!r}"
        raise ValueError(message)
    return rate * 100


def _as_decimal(floor: float) -> Decimal:
    """Convert a floor through its printed form, so that 90 compares as exactly 90."""
    return Decimal(str(floor))


def _missed(name: str, measured: Decimal, floor: float) -> str:
    """Word one missed floor; the figure is cut, not rounded, so it never reads as the floor."""
    shown = measured.quantize(_TENTH, rounding=ROUND_DOWN)
    return f"{name}: {shown}% is below the floor of {floor:g}%"


if __name__ == "__main__":
    sys.exit(main())
