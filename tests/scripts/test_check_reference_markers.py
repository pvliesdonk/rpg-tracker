# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the body markers of a reference page: sources, observations and test pins."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts.check_references import Reference, defines, findings, main
from tests.scripts.test_check_references import INDEX, meta, page_text

PAGES = frozenset({"page.md"})
PIN = "tests/test_a.py::test_a"


def problems(body: str, repo_root: Path = Path("/nonexistent")) -> list[str]:
    """The findings for page.md with ``body``, without the path prefix.

    Its frontmatter declares one source, ``spec``.
    """
    ref = Reference(path=Path("page.md"), meta=meta(), body=body)
    return [line.removeprefix("page.md: ") for line in findings(ref, PAGES, repo_root)]


@pytest.mark.small
@pytest.mark.parametrize(
    "body",
    [
        "Text [source: spec].",
        "Text [source:spec ].",
        "Seen [observed: ran `git log` on git 2.47].",
        "Guessed [unverified].",
        "Guessed [unverified: from the changelog].",
        "See the [source](https://example.org) and [pins](#pins).",  # links, not markers
        "See the [source][1].\n\n[1]: https://example.org",  # a reference link
        "Text\n\n   [pins]: #pins",  # an indented link definition
    ],
)
def test_a_well_formed_marker_has_no_finding(body: str) -> None:
    assert problems(body) == []


@pytest.mark.small
@pytest.mark.parametrize(
    ("body", "finding"),
    [
        ("[source: other]", "`[source: other]` names no source declared in `sources`"),
        ("[source]", "`[source]` names no source id"),
        ("[source: ]", "`[source]` names no source id"),
        ("[observed]", "`[observed]` needs its evidence: what was run, or which fixture"),
        ("[pins]", "`[pins]` names no test"),
        (
            "Holds [observed]: yes",
            "`[observed]` needs its evidence: what was run, or which fixture",
        ),
    ],
)
def test_a_malformed_marker_is_a_finding(body: str, finding: str) -> None:
    assert problems(body) == [finding]


@pytest.mark.small
def test_a_marker_naming_no_declared_source_is_found_when_sources_is_unusable() -> None:
    ref = Reference(path=Path("page.md"), meta=meta(sources="spec"), body="[source: spec]")
    assert "page.md: `[source: spec]` names no source declared in `sources`" in findings(ref, PAGES)


@pytest.mark.small
@pytest.mark.parametrize(
    "body",
    [
        "`[source: x]`",
        "``a ` [source: x]``",  # a span of two backticks holds a single one
        "`one line\n[source: x]`",  # a span continues on the next line of its paragraph
        "```\n[source: x]\n```",
        "~~~~md\na\n~~~\n[source: x]\n~~~~",  # closed only by a fence as long
        "- item\n\n  ```\n  [source: x]\n  ```",  # a fence indented under a list item
        "```\n[source: x]\n",  # an unclosed fence runs to the end
        "<!-- [source: x] -->",
        "<!-- [source: x]",  # an unclosed comment runs to the end
    ],
)
def test_markers_in_code_and_comments_are_not_read(body: str) -> None:
    assert problems(body) == []


@pytest.mark.small
@pytest.mark.parametrize(
    "body",
    [
        "[observed: `uv run pytest`]",  # a code span inside the argument
        "[source: *x*]",  # emphasis
        "[pins: tests/test_a.py::test_a,\ntests/test_b.py::test_b]",  # a line break
    ],
)
def test_a_marker_split_by_markup_is_not_read(body: str) -> None:
    # A limit, not a goal: #104 would read these.
    assert problems(body) == []


@pytest.mark.small
@pytest.mark.parametrize(
    "body",
    [
        "`code` [source: x] `code`",
        "```\ncode\n```\n[source: x]",
        "`opened\n\n[source: x] `",  # a span ends at a blank line
        "Inline ```code``` [source: x]",  # three backticks inside a line open no fence
        "[source: spec][source: x]",  # two markers side by side
        "Default timeout [source: x]: 30 s.",  # a colon after a marker in prose
        "<!--\n```\n-->\n[source: x]",  # a fence opens only outside a comment
        "<!-- a ` b -->\n[source: x] and `c`",  # a span opens only outside a comment
        "Use \\` then [source: x] and `c`",  # an escaped backtick opens no span
        "`<!--` [source: x] `-->`",  # a comment opens only outside a code span
        "```code``` [source: x]",  # a span at the start of a line, not a fence
        "`[pins: tests/x.py` then [source: x]",  # a marker in code ends with the code
        "\\\\`[source: y]` [source: x]",  # an escaped backslash, then a code span
    ],
)
def test_a_marker_beside_code_is_read(body: str) -> None:
    assert problems(body) == ["`[source: x]` names no source declared in `sources`"]


@pytest.mark.small
@pytest.mark.parametrize(
    "pin",
    [
        "tests/helpers.py::test_a",  # not a test_*.py file
        "tests/test_a.py::helper",  # not a test_* function
        "tests/test_a.py::TestA::test_a",  # in a class
        "src/test_a.py::test_a",  # not under tests/
        "tests/test_a.py",  # no test named
        "client/src/a.test.ts::adds",  # a client test, #98
    ],
)
def test_a_pin_that_names_no_pytest_function_is_a_finding(pin: str) -> None:
    assert problems(f"[pins: {pin}]") == [
        f"`[pins: {pin}]` must name a test as tests/<path>/test_<file>.py::test_<name>"
    ]


@pytest.mark.small
@pytest.mark.parametrize(
    ("source", "found"),
    [
        ("def test_a():\n    pass\n", True),
        ("async def test_a():\n    pass\n", True),
        ("def test_b():\n    pass\n", False),
        ("class TestA:\n    def test_a(self):\n        pass\n", False),
        ("def helper():\n    def test_a():\n        pass\n", False),
        ("def test_a(:\n", False),
    ],
)
def test_defines_finds_a_function_at_the_top_level_only(source: str, *, found: bool) -> None:
    assert defines(source, "test_a") is found


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repository root with tests/test_a.py, which defines test_a."""
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("def test_a():\n    pass\n", encoding="utf-8")
    return tmp_path


@pytest.mark.medium
def test_a_pin_to_a_defined_test_has_no_finding(repo: Path) -> None:
    assert problems(f"[pins: {PIN}]", repo) == []


@pytest.mark.medium
def test_each_pin_in_a_list_is_checked(repo: Path) -> None:
    assert problems(f"[pins: {PIN}, tests/test_b.py::test_b]", repo) == [
        "`[pins: tests/test_b.py::test_b]` names tests/test_b.py, which does not exist"
    ]


@pytest.mark.medium
def test_a_pin_to_an_undefined_test_is_a_finding(repo: Path) -> None:
    assert problems("[pins: tests/test_a.py::test_gone]", repo) == [
        (
            "`[pins: tests/test_a.py::test_gone]` names no function `test_gone` "
            "defined at the top level of tests/test_a.py"
        )
    ]


@pytest.mark.medium
def test_a_pinned_file_with_a_byte_order_mark_is_read(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text("\ufeffdef test_a():\n    pass\n", encoding="utf-8")
    assert problems(f"[pins: {PIN}]", repo) == []


@pytest.mark.medium
def test_a_pinned_file_that_cannot_be_read_is_a_finding(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_bytes(b"def test_a(): pass\n\xff\n")
    assert problems(f"[pins: {PIN}]", repo) == [
        f"`[pins: {PIN}]` names tests/test_a.py: not UTF-8 text"
    ]


@pytest.mark.medium
def test_a_pin_outside_tests_is_a_finding(repo: Path) -> None:
    (repo / "other").mkdir()
    (repo / "other" / "test_a.py").write_text("def test_a():\n    pass\n", encoding="utf-8")
    pin = "tests/../other/test_a.py::test_a"
    assert problems(f"[pins: {pin}]", repo) == [f"`[pins: {pin}]` names a file outside tests/"]


@pytest.mark.medium
def test_main_reads_the_page_body_and_pins_from_the_repo_root(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    bundle = repo / "reference"
    bundle.mkdir()
    (bundle / "index.md").write_text(INDEX, encoding="utf-8")
    body = f"[source: spec] [pins: {PIN}] [source: gone]"
    (bundle / "page.md").write_text(page_text(meta()) + body, encoding="utf-8")
    argv = ["--root", str(bundle), "--repo-root", str(repo), "--quiet"]
    assert main(argv) == 1
    assert capsys.readouterr().err == (
        f"{bundle / 'page.md'}: `[source: gone]` names no source declared in `sources`\n"
    )
