# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that holds the reference pages to their contract.

``scripts/check_references.py`` is the mechanical half of the contract the
``researching-references`` skill describes. ``make references`` runs it on
``docs/design/reference/`` and prints a stale page in its summary; these
tests check the rules themselves, and that the bundle in this repository
passes them.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import pytest

from scripts.check_references import (
    DEFAULT_ROOT,
    Reference,
    _check_actor_entry,
    bundle_findings,
    check_pin,
    discover,
    expiry,
    findings,
    load,
    main,
    parse_reference,
    summary_line,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
NOWHERE = Path("/nonexistent")
TODAY = dt.date(2026, 12, 13)


def meta(**changes: Any) -> dict[str, Any]:  # noqa: ANN401 - any frontmatter value
    """Frontmatter that holds the contract, with ``changes`` applied; None removes a key."""
    base: dict[str, Any] = {
        "type": "Reference",
        "title": "A subject",
        "description": "What was researched",
        "subject_version": "1.0",
        "valid_for": "1.x",
        "generated": {"by": "process:researching-references", "at": "2026-12-13T10:00:00Z"},
        "stale_after": "2027-06-13T10:00:00Z",
        "sources": [{"id": "spec", "resource": "https://example.org", "accessed": "2026-12-13"}],
    }
    base.update(changes)
    return {k: v for k, v in base.items() if v is not None}


def problems_of(body: str = "- A claim. [source: spec]\n", **changes: Any) -> list[str]:  # noqa: ANN401
    """Findings for an in-memory page; it names no file, so nothing is read from disk."""
    ref = Reference(path=Path("page.md"), meta=meta(**changes), body=body)
    return [p.removeprefix("page.md: ") for p in findings(ref, repo_root=NOWHERE, root=NOWHERE)]


def page_text(body: str = "- A claim. [source: spec]\n", **changes: Any) -> str:  # noqa: ANN401
    import yaml  # noqa: PLC0415 - only the file-writing tests need it

    return f"---\n{yaml.safe_dump(meta(**changes))}---\n{body}"


def write_bundle(root: Path, *pages: tuple[str, str]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "index.md").write_text('---\nokf_version: "0.3"\n---\n# References\n')
    (root / "log.md").write_text("# Log\n\n## 2026-12-13\n\n- New page.\n")
    for name, text in pages:
        (root / name).write_text(text)


# The page contract, read from memory.


@pytest.mark.small
def test_a_page_that_holds_the_contract_has_no_finding() -> None:
    assert problems_of() == []


@pytest.mark.small
def test_parse_reads_a_page_with_windows_line_endings() -> None:
    ref = parse_reference(Path("p.md"), "---\r\ntitle: T\r\n---\r\nbody\r\n")
    assert (ref.meta, ref.body) == ({"title": "T"}, "body\n")


@pytest.mark.small
def test_parse_reads_a_byte_order_mark_and_trailing_spaces() -> None:
    ref = parse_reference(Path("p.md"), "\ufeff--- \ntitle: T\n---\t\nbody\n")
    assert (ref.meta, ref.body) == ({"title": "T"}, "body\n")


@pytest.mark.small
def test_parse_reads_frontmatter_that_ends_the_file() -> None:
    ref = parse_reference(Path("p.md"), "---\ntitle: T\n---")
    assert (ref.meta, ref.body) == ({"title": "T"}, "")


@pytest.mark.small
def test_parse_splits_frontmatter_from_body() -> None:
    ref = parse_reference(Path("p.md"), "---\ntitle: T\n---\nbody\n")
    assert (ref.meta, ref.body) == ({"title": "T"}, "body\n")


@pytest.mark.small
@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("no frontmatter\n", "no YAML frontmatter block"),
        ("---\ntitle: [unclosed\n---\nbody\n", "frontmatter is not valid YAML"),
        ("---\n- a list\n---\nbody\n", "frontmatter must be a YAML mapping"),
        ("---\n---\nbody\n", "frontmatter must be a YAML mapping"),
        ("---\ntitle: T\n---body\n", "no YAML frontmatter block"),
    ],
)
def test_parse_refuses_a_page_without_a_frontmatter_mapping(text: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parse_reference(Path("p.md"), text)


@pytest.mark.small
def test_every_missing_or_empty_key_is_named() -> None:
    assert problems_of(title="  ", sources=None, valid_for=None) == [
        "missing frontmatter key `valid_for`",
        "missing frontmatter key `sources`",
        "`title` must not be empty",
        "`sources` must be a non-empty list",
        "`[source: spec]` names no declared source",
    ]


@pytest.mark.small
def test_a_page_without_generated_misses_only_that_key() -> None:
    assert problems_of(generated=None) == ["missing frontmatter key `generated`"]


@pytest.mark.small
def test_a_type_other_than_reference_is_refused() -> None:
    assert problems_of(type="Concept") == ["`type` must be 'Reference', got 'Concept'"]


@pytest.mark.small
def test_an_empty_stale_after_is_reported_once_as_missing() -> None:
    assert problems_of(stale_after=None) == ["missing frontmatter key `stale_after`"]
    page = Reference(path=Path("p.md"), meta={**meta(), "stale_after": None}, body="[source: spec]")
    assert findings(page, repo_root=NOWHERE, root=NOWHERE) == [
        "p.md: missing frontmatter key `stale_after`"
    ]


@pytest.mark.small
def test_a_stale_after_that_is_no_timestamp_is_refused() -> None:
    assert problems_of(stale_after="next year") == [
        (
            "`stale_after` must be an ISO 8601 datetime with an explicit offset "
            "(YYYY-MM-DDTHH:MM:SS+HH:MM) or a calendar date (YYYY-MM-DD), got 'next year'"
        )
    ]


@pytest.mark.small
@pytest.mark.parametrize(
    ("at", "valid"),
    [
        (dt.date(2026, 9, 12), True),
        ("2026-09-12", True),
        ("2026-09-12T10:00:00+02:00", True),
        ("2026-09-12t10:00:00.123456789z", True),
        ("2016-12-31T23:59:60Z", True),
        (dt.datetime(2026, 9, 12, 10, tzinfo=dt.UTC), True),
        # OKF 0.3 §13.2: "A date-time without an offset stays invalid."
        ("2026-09-12T10:00:00", False),
        (dt.datetime(2026, 9, 12, 10), False),  # noqa: DTZ001 - the missing zone is the case
        ("12 September 2026", False),
        ("2026-02-30", False),
        ("2026-02-30T10:00:00Z", False),
        ("2026-09-12T10:00:61Z", False),
        ("2026-09-12T10:00:00+24:00", False),
        (20260912, False),
    ],
)
def test_checker_reads_at_as_an_okf_timestamp(at: object, valid: bool) -> None:  # noqa: FBT001
    problems = _check_actor_entry("verified[0]", {"by": "human:a", "at": at})
    assert (not problems) is valid, problems


@pytest.mark.small
@pytest.mark.parametrize("by", ["team:docs", "svc:bot", "human:a b", "process:x\ty", "agent/1.0"])
def test_checker_accepts_any_okf_actor(by: str) -> None:
    # OKF 0.3 §7: "Consumers MUST accept other schemes".
    assert _check_actor_entry("verified[0]", {"by": by, "at": "2026-11-21"}) == []


@pytest.mark.small
def test_checker_rejects_a_string_with_neither_actor_form() -> None:
    assert _check_actor_entry("verified[0]", {"by": "Jane Doe", "at": "2026-11-21"}) == [
        (
            "`verified[0].by` must follow the OKF actor convention "
            "(<scheme>:<id> or <producer>/<version>), got 'Jane Doe'"
        )
    ]


@pytest.mark.small
def test_generated_must_be_a_mapping() -> None:
    assert problems_of(generated="today") == ["`generated` must be a mapping with `by` and `at`"]


@pytest.mark.small
def test_verified_may_be_one_mapping_but_not_a_string() -> None:
    one = {"by": "human:a", "at": "2026-12-13T11:00:00Z"}
    assert problems_of(verified=one) == []
    assert problems_of(verified="yes") == [
        "`verified` must be a list of `{by, at}` mappings, or one such mapping"
    ]


@pytest.mark.small
def test_each_verified_entry_is_checked() -> None:
    assert problems_of(verified=[{"by": "human:a", "at": "2026-12-13"}, "x"]) == [
        "`verified[1]` must be a mapping with `by` and `at`"
    ]


@pytest.mark.small
@pytest.mark.parametrize(
    ("generated", "verified", "tier"),
    [
        ({"by": "p:x", "at": "2026-11-21T10:00:00Z"}, "2026-11-21T11:00:00Z", "human-reviewed"),
        ({"by": "p:x", "at": "2026-11-21T10:00:00Z"}, "2026-11-21T10:00:00Z", "human-reviewed"),
        ({"by": "p:x", "at": "2026-11-21T10:00:00Z"}, "2026-11-21T09:00:00Z", "unverified"),
        ({"by": "p:x"}, "2026-11-21T09:00:00Z", "unverified"),
        ("not a mapping", "2026-11-21T09:00:00Z", "unverified"),
        (None, "2026-11-21T09:00:00Z", "human-reviewed"),
    ],
)
def test_checker_counts_only_current_reviews(generated: object, verified: str, tier: str) -> None:
    # OKF 0.3 §5.3: "Consumers MUST calculate the trust tier only from
    # current events".
    page: dict[str, object] = {"verified": [{"by": "human:a", "at": verified}]}
    if generated is not None:
        page["generated"] = generated
    assert Reference(path=Path("x.md"), meta=page, body="").trust_tier == tier


@pytest.mark.small
def test_a_review_by_a_process_makes_a_page_machine_confirmed() -> None:
    ref = Reference(
        path=Path("x.md"), meta={"verified": {"by": "process:x", "at": "2026-12-13"}}, body=""
    )
    assert ref.trust_tier == "machine-confirmed"


@pytest.mark.small
@pytest.mark.parametrize("status", [["stable"], {"stable": True}])
def test_a_status_that_is_no_string_is_refused(status: object) -> None:
    assert problems_of(status=status) == [
        f"`status` must be one of ['deprecated', 'draft', 'stable'], got {status!r}"
    ]


@pytest.mark.small
def test_an_unknown_status_is_refused() -> None:
    assert problems_of(status="final") == [
        "`status` must be one of ['deprecated', 'draft', 'stable'], got 'final'"
    ]


@pytest.mark.small
def test_a_deprecated_page_names_its_successor() -> None:
    assert problems_of(status="deprecated") == [
        (
            "`status: deprecated` requires `superseded_by: <file under the reference root>`; "
            "a deprecated page with no successor is re-researched, not retired"
        )
    ]


@pytest.mark.small
def test_each_source_has_an_id_a_resource_and_an_accessed_date() -> None:
    sources = [
        {"id": "a", "resource": "https://a", "accessed": "2026-12-13"},
        {"id": "a", "resource": "https://b", "accessed": "2026-12-13"},
        {"resource": " ", "accessed": "2026-12-13T10:00:00Z"},
        "a string",
        {"id": "b", "resource": "https://b", "accessed": dt.date(2026, 12, 13)},
        {"id": "c", "resource": "https://c", "accessed": dt.datetime(2026, 12, 13, tzinfo=dt.UTC)},
        {"id": "d", "resource": "https://d", "accessed": "2026-02-30"},
    ]
    assert problems_of(body="[source: a]", sources=sources) == [
        "sources[1] duplicates id 'a'",
        "sources[2] has no `id`",
        "sources[2] (?) has no `resource` (OKF's URI field)",
        "sources[2] (?) needs a calendar `accessed` date (YYYY-MM-DD)",
        "sources[3] must be a mapping with id, resource, accessed (title recommended)",
        "sources[5] (c) needs a calendar `accessed` date (YYYY-MM-DD)",
        "sources[6] (d) needs a calendar `accessed` date (YYYY-MM-DD)",
    ]


@pytest.mark.small
def test_every_marker_is_checked() -> None:
    body = "[source] [source: other] [observed] [observed: ran it] [pins] [pins: x.py] [unverified]"
    assert problems_of(body=body) == [
        "`[source]` marker without a source id",
        "`[source: other]` names no declared source",
        "`[observed]` marker without its evidence: say what was run or which fixture",
        "`[pins]` marker without a test id",
        (
            "`[pins: x.py]` is neither a pytest test (tests/file.py::test_name, optionally "
            "tests/file.py::TestClass::test_name) nor a Vitest test "
            "(client/file.test.ts::describe title > test title)"
        ),
    ]


@pytest.mark.small
def test_a_page_with_no_sourced_or_observed_claim_is_memory() -> None:
    assert problems_of(body="- A claim. [unverified]\n<!-- [source: spec] -->\n") == [
        "no `[source: id]` or `[observed: how]` claim at all: this is memory, not a reference"
    ]


@pytest.mark.small
def test_a_bracket_in_a_pin_is_written_escaped() -> None:
    ref = Reference(
        path=Path("p.md"), meta={}, body=r"[pins: client/a.test.ts::adds [%s\]] [source: x]"
    )
    assert ref.markers == (("pins", "client/a.test.ts::adds [%s]"), ("source", "x"))


@pytest.mark.small
def test_a_link_whose_text_is_a_marker_kind_is_no_marker() -> None:
    body = "see [source](https://example.org), [observed][1] and [unverified]"
    ref = Reference(path=Path("p.md"), meta={}, body=body)
    assert ref.markers == (("unverified", ""),)


@pytest.mark.small
def test_markers_in_code_are_examples_not_claims() -> None:
    body = "`[source: fake]`\n```\n[pins: tests/nope.py::test_x]\n```\n[observed: ran it]\n"
    ref = Reference(path=Path("p.md"), meta={}, body=body)
    assert ref.markers == (("observed", "ran it"),)


@pytest.mark.small
def test_a_pin_may_wrap_across_lines() -> None:
    body = "[pins: client/src/a.test.ts::outer >\n  a long title]"
    ref = Reference(path=Path("p.md"), meta={}, body=body)
    assert ref.markers == (("pins", "client/src/a.test.ts::outer > a long title"),)


@pytest.mark.small
def test_markers_in_html_comments_are_guidance_not_claims() -> None:
    ref = Reference(path=Path("p.md"), meta={}, body="<!-- [source: x] -->\n[observed: ran it]")
    assert ref.markers == (("observed", "ran it"),)


# Staleness.


@pytest.mark.small
@pytest.mark.parametrize(
    ("stale_after", "reason"),
    [
        ("2026-12-14", None),
        ("2026-12-13", "stale since 2026-12-13 (`stale_after`)"),
        # 01:00 at +02:00 is still 12 December in UTC.
        ("2026-12-13T01:00:00+02:00", "stale since 2026-12-13T01:00:00+02:00 (`stale_after`)"),
        ("never", None),
    ],
)
def test_a_page_is_stale_from_the_utc_day_of_its_stale_after(
    stale_after: str, reason: str | None
) -> None:
    ref = Reference(path=Path("p.md"), meta=meta(stale_after=stale_after), body="")
    assert expiry(ref, TODAY) == reason


@pytest.mark.small
def test_a_deprecated_page_is_never_stale() -> None:
    ref = Reference(
        path=Path("p.md"), meta=meta(stale_after="2000-01-01", status="deprecated"), body=""
    )
    assert expiry(ref, TODAY) is None


@pytest.mark.small
def test_the_summary_line_asks_for_re_research_only_when_stale() -> None:
    fresh = Reference(path=Path("p.md"), meta=meta(), body="[source: spec] [pins: a, b]")
    stale = Reference(path=Path("p.md"), meta=meta(stale_after="2026-01-01"), body="")
    assert summary_line(fresh, TODAY) == (
        "p.md: status=stable trust=unverified subject_version=1.0 valid_for=1.x "
        "generated=2026-12-13T10:00:00Z stale_after=2027-06-13T10:00:00Z "
        "[1 source, 0 observed, 0 unverified, 1 pins]"
    )
    assert summary_line(stale, TODAY).endswith(
        "  <- RE-RESEARCH: stale since 2026-01-01 (`stale_after`)"
    )


@pytest.mark.small
def test_the_summary_line_copes_with_a_generated_that_is_no_mapping() -> None:
    ref = Reference(path=Path("p.md"), meta=meta(generated="today"), body="")
    assert " generated=None " in summary_line(ref, TODAY)


# Pins name a test that exists: the files are the behaviour.


PYTEST_SOURCE = """
def test_top():
    pass

async def test_async():
    pass

def helper():
    pass

class TestGroup:
    def test_inside(self):
        pass

    @pytest.mark.small
    def test_marked(self):
        pass

    @pytest.mark.skip
    def test_skipped(self):
        pass

@pytest.mark.skipif(True, reason="never")
def test_skipped_if():
    pass

@pytest.mark.skipif(sys.platform == "win32", reason="not on Windows")
def test_skipped_on_windows():
    pass

@pytest.mark.skipif
def test_skipif_without_condition():
    pass

@decorate
def test_decorated():
    pass

@pytest.mark.xfail(reason="not yet")
def test_xfail():
    pass

@pytest.mark.skipif(condition=True, reason="never")
def test_skipif_keyword():
    pass

@pytest.mark.skip(reason="later")
class TestSkipped:
    def test_inside(self):
        pass

class TestMarkedInside:
    pytestmark = pytest.mark.skip

    def test_inside(self):
        pass

@mark.skip
def test_bare_mark():
    pass
"""

PYTEST_SKIPPED_MODULES = {
    "test_skip_one.py": "pytestmark = pytest.mark.skip\ndef test_top():\n    pass\n",
    "test_skip_list.py": (
        "pytestmark = [pytest.mark.small, pytest.mark.skipif(True, reason='x')]\n"
        "def test_top():\n    pass\n"
    ),
    "test_skip_annotated.py": (
        "pytestmark: list = [pytest.mark.skip]\ndef test_top():\n    pass\n"
    ),
    "test_annotated_only.py": "pytestmark: list\ndef test_top():\n    pass\n",
    "test_marked.py": "pytestmark = pytest.mark.small\nother = 1\ndef test_top():\n    pass\n",
}

VITEST_SOURCE = """
describe('purse', { tags: ['small'] }, () => {
\tit("adds, then keeps", () => {});
\tit.each([1, 2])(
\t\t`refuses %s`,
\t\t() => {}
\t);
});
const note = 'not a title';
expect(note).toBe('only asserted');
test.each([[1, 2], [3, 4]])('adds %i and %i', () => {});
it.skip('skipped', () => {});
// it('commented out', () => {});
/* it('block commented', () => {}); */
it('a // b', () => {});
it.todo('to do');
test.skipIf(true)('skipped if', () => {});
test.skipIf(process.platform === 'win32')('not on windows', () => {});
describe('first', () => {
	it.skip('twice', () => {});
});
describe('second', () => {
	it('twice', () => {});
});
describe('third', () => {
	it.skip('only skipped', () => {});
});
describe.skip('third', () => {
	it('only skipped', () => {});
});
describe.skip('skipped block', () => {
	it('runs not', () => {});
});
test("outside", () => {});
describe("wallet", () => {
	// a comment with ( a parenthesis
	const s = ") (";
	it('it\\'s [%s] here', () => {});
	it(`back\\\\slash`, () => {});
});
describe('tricky', () => {
	expect(/x/.test('ghost')).toBe(false);
	schema.describe('sneaky');
	const fixture = "it('in a string', () => {})";
	describe('empty block', () => {});
	it.runIf(false)('never', () => {});
	it.runIf(true)('always', () => {});
	it.fails('inverted', () => {});
	it.each<{ a: number }>([{ a: 1 }])('typed $a', () => {});
	describe('middle', () => {
		it('deep', () => {});
	});
});
describe('unclosed', () => {
	it('inside', () => {});
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text(PYTEST_SOURCE)
    (tmp_path / "tests" / "test_broken.py").write_text("def test_(:\n")
    for name, source in PYTEST_SKIPPED_MODULES.items():
        (tmp_path / "tests" / name).write_text(source)
    (tmp_path / "tests" / "sub").mkdir()
    (tmp_path / "tests" / "sub" / "x_test.py").write_text(PYTEST_SOURCE)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "test_out.py").write_text(PYTEST_SOURCE)
    (tmp_path / "client" / "src").mkdir(parents=True)
    (tmp_path / "client" / "src" / "purse.test.ts").write_text(VITEST_SOURCE)
    (tmp_path / "out.test.ts").write_text(VITEST_SOURCE)
    return tmp_path


@pytest.mark.medium
@pytest.mark.parametrize(
    "pin",
    [
        "tests/test_x.py::test_top",
        "tests/test_x.py::test_async",
        "tests/test_x.py::TestGroup::test_inside",
        "client/src/purse.test.ts::purse > adds, then keeps",
        "client/src/purse.test.ts::purse > refuses %s",
        "client/src/purse.test.ts::adds %i and %i",
        "client/src/purse.test.ts::outside",
        "client/src/purse.test.ts::wallet > it's [%s] here",
        "client/src/purse.test.ts::wallet > back\\slash",
        "client/src/purse.test.ts::unclosed > inside",
        "client/src/purse.test.ts::tricky > always",
        "client/src/purse.test.ts::tricky > typed $a",
        "client/src/purse.test.ts::tricky > middle > deep",
        "tests/sub/x_test.py::test_top",
        "tests/test_x.py::TestGroup::test_marked",
        "tests/test_marked.py::test_top",
        "tests/test_annotated_only.py::test_top",
        "tests/test_x.py::test_skipped_on_windows",
        "tests/test_x.py::test_skipif_without_condition",
        "tests/test_x.py::test_decorated",
        "client/src/purse.test.ts::not on windows",
        "client/src/purse.test.ts::second > twice",
        "client/src/purse.test.ts::a // b",
    ],
)
def test_a_pin_to_an_existing_test_holds(repo: Path, pin: str) -> None:
    assert check_pin(pin, repo) == ""


@pytest.mark.medium
@pytest.mark.parametrize(
    ("pin", "problem"),
    [
        ("tests/test_x.py::test_missing", "names 'test_missing', which is not defined"),
        ("tests/test_x.py::TestOther::test_inside", "names 'TestOther::test_inside', which"),
        ("tests/test_x.py::test_inside", "names 'test_inside', which is not defined"),
        ("tests/test_broken.py::test_", "names 'test_', which is not defined"),
        ("tests/test_gone.py::test_top", "names tests/test_gone.py, which does not exist"),
        ("tests/../scripts/test_out.py::test_top", "resolves outside tests/"),
        ("client/src/purse.test.ts::purse > not a title", "names 'not a title', which is not the"),
        ("client/src/purse.test.ts::only asserted", "names 'only asserted', which is not the"),
        (
            "client/src/purse.test.ts::wallet > adds, then keeps",
            (
                "names 'adds, then keeps', which is not the title of a describe block or test "
                "inside 'wallet'"
            ),
        ),
        ("client/src/purse.test.ts::wallet > outside", "names 'outside', which is not the"),
        ("client/src/purse.test.ts::purse > wallet", "names 'wallet', which is not the"),
        ("client/src/purse.test.ts::wallet > purse", "names 'purse', which is not the"),
        ("client/src/purse.test.ts::wallet2 > outside", "names 'wallet2', which is not the"),
        (
            "client/src/purse.test.ts::skipped",
            "names 'skipped', which never runs or is marked to fail",
        ),
        (
            "client/src/purse.test.ts::first > twice",
            "names 'twice', which never runs or is marked to fail",
        ),
        (
            "client/src/purse.test.ts::third > only skipped",
            "names 'only skipped', which never runs",
        ),
        ("client/src/purse.test.ts::tricky > ghost", "names 'ghost', which is not the"),
        ("client/src/purse.test.ts::tricky > sneaky", "names 'sneaky', which is not the"),
        ("client/src/purse.test.ts::tricky > in a string", "names 'in a string', which is not"),
        ("client/src/purse.test.ts::tricky > empty block", "names 'empty block', which is not"),
        ("client/src/purse.test.ts::purse", "names 'purse', which is not the"),
        ("client/src/purse.test.ts::tricky > never", "names 'never', which never runs"),
        ("client/src/purse.test.ts::tricky > inverted", "names 'inverted', which never runs"),
        ("client/src/purse.test.ts::tricky > deep", "names 'deep', which is not the title"),
        ("client/src/purse.test.ts::deep", "names 'deep', which is not the title"),
        ("client/src/purse.test.ts::runs not", "names 'runs not', which is not the title"),
        ("client/src/purse.test.ts::twice", "names 'twice', which is not the title"),
        ("tests/conftest.py::test_helper", "is neither a pytest test"),
        ("tests/helpers.py::test_q", "is neither a pytest test"),
        ("client/src/a.test.js::x", "is neither a pytest test"),
        ("client/scripts/x.test.ts::x", "is neither a pytest test"),
        ("tests/test_x.py::test_xfail", "which is marked skip or xfail in"),
        ("tests/test_x.py::test_skipif_keyword", "which is marked skip or xfail in"),
        ("client/src/purse.test.ts::to do", "names 'to do', which never runs or is marked to fail"),
        (
            "client/src/purse.test.ts::skipped if",
            "names 'skipped if', which never runs or is marked to fail",
        ),
        (
            "client/src/purse.test.ts::skipped block > runs not",
            "names 'skipped block', which never runs",
        ),
        ("tests/test_x.py::TestGroup::test_skipped", "which is marked skip or xfail in"),
        ("tests/test_x.py::test_skipped_if", "which is marked skip or xfail in"),
        ("tests/test_x.py::TestSkipped::test_inside", "which is marked skip or xfail in"),
        ("tests/test_skip_one.py::test_top", "which is marked skip or xfail in"),
        ("tests/test_skip_annotated.py::test_top", "which is marked skip or xfail in"),
        ("tests/test_x.py::TestMarkedInside::test_inside", "which is marked skip or xfail in"),
        ("tests/test_x.py::test_bare_mark", "which is marked skip or xfail in"),
        ("client/src/purse.test.ts::commented out", "names 'commented out', which is not the"),
        ("client/src/purse.test.ts::block commented", "names 'block commented', which is"),
        ("tests/test_skip_list.py::test_top", "which is marked skip or xfail in"),
        ("client/src/gone.test.ts::purse", "names client/src/gone.test.ts, which does not exist"),
        ("client/../out.test.ts::purse", "is neither a pytest test"),
    ],
)
def test_a_pin_to_a_missing_test_is_refused(repo: Path, pin: str, problem: str) -> None:
    assert problem in check_pin(pin, repo)


@pytest.mark.medium
def test_several_pins_in_one_marker_are_each_checked(repo: Path) -> None:
    body = (
        "[source: spec] [pins: tests/test_x.py::test_top, "
        "client/src/purse.test.ts::purse > adds, then keeps,tests/test_x.py::test_gone]"
    )
    ref = Reference(path=Path("p.md"), meta=meta(), body=body)
    assert findings(ref, repo_root=repo, root=repo) == [
        (
            "p.md: `[pins: tests/test_x.py::test_gone]` names 'test_gone', which is not defined in "
            "tests/test_x.py"
        )
    ]


# A successor is a file under the reference root.


@pytest.mark.medium
@pytest.mark.parametrize(
    ("status", "target", "problems"),
    [
        ("deprecated", "new.md", []),
        (
            "deprecated",
            "../outside.md",
            ["`superseded_by` names '../outside.md', which is outside"],
        ),
        ("deprecated", "index.md", ["names 'index.md', which is not another reference page"]),
        ("deprecated", "p.md", ["names 'p.md', which is not another reference page"]),
        ("deprecated", "sub/new.md", ["`superseded_by` names 'sub/new.md', which is in a subd"]),
        ("deprecated", "gone.md", ["`superseded_by` names 'gone.md', which does not exist under"]),
        ("stable", "new.md", ["`superseded_by` is only meaningful with `status: deprecated`"]),
    ],
)
def test_a_successor_is_a_page_under_the_root(
    tmp_path: Path, status: str, target: str, problems: list[str]
) -> None:
    root = tmp_path / "reference"
    root.mkdir()
    (root / "new.md").write_text("")
    (root / "index.md").write_text("")
    (root / "p.md").write_text("")
    (root / "sub").mkdir()
    (root / "sub" / "new.md").write_text("")
    (tmp_path / "outside.md").write_text("")
    ref = Reference(
        path=root / "p.md", meta=meta(status=status, superseded_by=target), body="[source: spec]"
    )
    found = findings(ref, repo_root=tmp_path, root=root)
    assert len(found) == len(problems)
    for line, problem in zip(found, problems, strict=True):
        assert problem in line


# The bundle and the command.


@pytest.mark.medium
def test_a_directory_with_no_page_is_no_bundle(tmp_path: Path) -> None:
    assert bundle_findings(tmp_path / "absent") == []
    assert discover(tmp_path / "absent") == []


@pytest.mark.medium
@pytest.mark.parametrize(
    ("index", "problem"),
    [
        (None, "index.md: missing; an OKF bundle root declares `okf_version` there"),
        ("# no frontmatter\n", "index.md: frontmatter is missing or not valid YAML"),
        ("---\nokf_version: [\n---\n", "index.md: frontmatter is missing or not valid YAML"),
        ("---\n- a list\n---\n", "index.md: frontmatter is missing or not valid YAML"),
        ('---\nokf_version: "0.2"\n---\n', 'index.md: must declare `okf_version: "0.3"`'),
        ("---\ntitle: x\n---\n", 'index.md: must declare `okf_version: "0.3"`'),
    ],
)
def test_the_bundle_root_declares_its_okf_version(
    tmp_path: Path, index: str | None, problem: str
) -> None:
    write_bundle(tmp_path, ("page.md", page_text()))
    if index is None:
        (tmp_path / "index.md").unlink()
    else:
        (tmp_path / "index.md").write_text(index)
    [found] = bundle_findings(tmp_path)
    assert problem in found


@pytest.mark.medium
def test_an_index_with_windows_line_endings_declares_its_version(tmp_path: Path) -> None:
    write_bundle(tmp_path, ("page.md", page_text()))
    (tmp_path / "index.md").write_bytes(b'---\r\nokf_version: "0.3"\r\n---\r\n')
    assert bundle_findings(tmp_path) == []


@pytest.mark.medium
def test_log_headings_are_dates(tmp_path: Path) -> None:
    write_bundle(tmp_path, ("page.md", page_text()))
    (tmp_path / "log.md").write_text("# Log\n\n## 2026-12-13\n\n## Last week  \n")
    assert bundle_findings(tmp_path) == [
        f"{tmp_path / 'log.md'}: heading `## Last week` is not a `## YYYY-MM-DD` date"
    ]


@pytest.mark.medium
def test_a_bundle_needs_no_log(tmp_path: Path) -> None:
    write_bundle(tmp_path, ("page.md", page_text()))
    (tmp_path / "log.md").unlink()
    assert bundle_findings(tmp_path) == []


@pytest.mark.medium
def test_discover_skips_the_navigation_files(tmp_path: Path) -> None:
    write_bundle(tmp_path, ("b.md", ""), ("a.md", ""), ("README.md", ""))
    assert discover(tmp_path) == [tmp_path / "a.md", tmp_path / "b.md"]


@pytest.mark.medium
def test_load_reports_a_page_it_cannot_parse(tmp_path: Path) -> None:
    (tmp_path / "p.md").write_text("no frontmatter")
    assert load(tmp_path / "p.md") == (
        None,
        f"{tmp_path / 'p.md'}: no YAML frontmatter block (--- ... ---) at the top",
    )


@pytest.mark.medium
def test_main_passes_a_clean_bundle_and_prints_its_summary(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_bundle(tmp_path, ("page.md", page_text()))
    assert main(["--root", str(tmp_path), "--repo-root", str(tmp_path)], today=TODAY) == 0
    out, err = capsys.readouterr()
    assert out.startswith(f"{tmp_path / 'page.md'}: status=stable")
    assert err == ""


@pytest.mark.medium
def test_main_fails_on_a_finding_and_names_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_bundle(tmp_path, ("bad.md", "no frontmatter"), ("page.md", page_text(title="")))
    assert main(["--root", str(tmp_path), "--quiet"], today=TODAY) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.splitlines() == [
        f"{tmp_path / 'bad.md'}: no YAML frontmatter block (--- ... ---) at the top",
        f"{tmp_path / 'page.md'}: `title` must not be empty",
    ]


@pytest.mark.medium
def test_main_fails_on_a_stale_page_only_when_strict(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_bundle(tmp_path, ("page.md", page_text(stale_after="2026-01-01")))
    assert main(["--root", str(tmp_path)], today=TODAY) == 0
    assert "<- RE-RESEARCH" in capsys.readouterr().out
    assert main(["--root", str(tmp_path), "--strict"], today=TODAY) == 1
    assert (
        capsys.readouterr().err
        == f"{tmp_path / 'page.md'}: stale since 2026-01-01 (`stale_after`)\n"
    )


@pytest.mark.medium
def test_main_reads_today_from_the_clock_when_not_given(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_bundle(tmp_path, ("page.md", page_text(stale_after="2000-01-01")))
    assert main(["--root", str(tmp_path), "--quiet", "--strict"]) == 1
    assert "stale since 2000-01-01" in capsys.readouterr().err


# This repository's own bundle.


@pytest.mark.medium
def test_references_are_dated_sourced_and_pinned() -> None:
    root = REPO_ROOT / DEFAULT_ROOT
    problems: list[str] = bundle_findings(root)
    for path in discover(root):
        ref, problem = load(path)
        if ref is None:
            problems.append(problem or f"{path}: unreadable")
            continue
        problems += findings(ref, repo_root=REPO_ROOT, root=root)
    assert not problems, "\n".join(problems)
