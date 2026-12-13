# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that checks the reference pages' frontmatter and their bundle."""

from __future__ import annotations

import datetime as dt
import os
from pathlib import Path
from typing import Any

import pytest
import yaml

from scripts.check_references import (
    DEFAULT_ROOT,
    REQUIRED_KEYS,
    TEXT_KEYS,
    Reference,
    bundle_findings,
    discover,
    expiry,
    findings,
    main,
    read_frontmatter,
    summary_line,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
PAGES = frozenset({"page.md", "successor.md"})
INDEX = '---\nokf_version: "0.3"\n---\n\n# References\n'


def meta(**changes: object) -> dict[str, Any]:
    """A page's frontmatter that passes every check, with ``changes`` applied."""
    base: dict[str, Any] = {
        "type": "Reference",
        "title": "A title",
        "description": "What the page is about",
        "subject_version": "1.0",
        "valid_for": "1.x",
        "generated": {"by": "process:researching-references", "at": "2026-12-01"},
        "stale_after": "2027-06-01",
        "sources": [{"id": "spec", "resource": "https://example.org", "accessed": "2026-12-01"}],
    }
    base.update(changes)
    return base


def problems(**changes: object) -> list[str]:
    """The findings for page.md with ``changes`` applied, without the path prefix."""
    ref = Reference(path=Path("page.md"), meta=meta(**changes))
    return [line.removeprefix("page.md: ") for line in findings(ref, PAGES)]


def page_text(data: dict[str, Any]) -> str:
    return f"---\n{yaml.safe_dump(data, sort_keys=False)}---\n\nBody.\n"


@pytest.mark.small
def test_a_complete_page_has_no_finding() -> None:
    assert problems() == []


@pytest.mark.small
@pytest.mark.parametrize("key", REQUIRED_KEYS)
def test_a_missing_key_is_one_finding(key: str) -> None:
    data = meta()
    del data[key]
    ref = Reference(path=Path("page.md"), meta=data)
    assert findings(ref, PAGES) == [f"page.md: missing frontmatter key `{key}`"]


@pytest.mark.small
@pytest.mark.parametrize("key", REQUIRED_KEYS)
def test_a_key_with_no_value_is_one_finding(key: str) -> None:
    assert problems(**{key: None}) == [f"missing frontmatter key `{key}`"]


@pytest.mark.small
def test_type_must_be_reference() -> None:
    assert problems(type="Concept") == ["`type` must be 'Reference', got 'Concept'"]


@pytest.mark.small
@pytest.mark.parametrize("key", TEXT_KEYS)
@pytest.mark.parametrize("value", ["  ", 1.0, ["a"]])
def test_a_text_key_must_be_text_that_is_not_blank(key: str, value: object) -> None:
    # The two axes are independent; each key is checked against each kind of value.
    assert problems(**{key: value}) == [f"`{key}` must be text that is not blank"]


@pytest.mark.small
@pytest.mark.parametrize(
    "value",
    [
        "2027-06-01",
        "2027-06-01T10:00:00+02:00",
        "2027-06-01T10:00:00.123456789z",
        "2026-12-31T23:59:60Z",  # a leap second
    ],
)
def test_stale_after_takes_a_date_or_a_date_time_with_an_offset(value: object) -> None:
    assert problems(stale_after=value) == []


@pytest.mark.small
@pytest.mark.parametrize(
    "value",
    [
        "2027-06-01T10:00:00",  # no offset
        "2027-06-01 10:00:00 +2",  # a YAML timestamp, not RFC 3339
        "20270601",  # ISO basic form
        "2027-02-30",
        "2027-13-01T10:00:00Z",
        "2027-06-01T10:00:61Z",
        "2027-06-01T10:00:00+24:00",
        "9999-12-31T23:59:60Z",  # the leap second falls past year 9999
        "0001-01-01T00:00:00+01:00",  # in UTC, before year 1
        "２０２７-06-01T10:00:00Z",  # noqa: RUF001 - fullwidth digits are the case
        "1 June 2027",
        2027,
    ],
)
def test_stale_after_refuses_anything_else(value: object) -> None:
    assert len(problems(stale_after=value)) == 1
    assert problems(stale_after=value)[0].startswith("`stale_after` must be a date")


@pytest.mark.small
@pytest.mark.parametrize("by", ["human:a", "team:docs", "agent/1.0"])
def test_generated_by_takes_either_actor_form(by: str) -> None:
    assert problems(generated={"by": by, "at": "2026-12-01"}) == []


@pytest.mark.small
@pytest.mark.parametrize("by", ["Jane Doe", ["human:a"], None])
def test_generated_by_refuses_what_is_no_actor(by: object) -> None:
    found = problems(generated={"by": by, "at": "2026-12-01"})
    assert found == [
        f"`generated.by` must be an OKF actor (<scheme>:<id> or <producer>/<version>), got {by!r}"
    ]


@pytest.mark.small
def test_generated_at_must_be_a_timestamp() -> None:
    found = problems(generated={"by": "human:a", "at": "2026-12-01T10:00:00"})
    assert found == [
        (
            "`generated.at` must be a date (YYYY-MM-DD) or a date-time with an offset, "
            "got '2026-12-01T10:00:00'"
        )
    ]


@pytest.mark.small
def test_generated_must_be_a_mapping() -> None:
    assert problems(generated="human:a") == ["`generated` must be a mapping with `by` and `at`"]


@pytest.mark.small
@pytest.mark.parametrize(
    "verified",
    [
        {"by": "human:a", "at": "2026-12-02"},
        [{"by": "human:a", "at": "2026-12-02"}, {"by": "process:refute", "at": "2026-12-02"}],
    ],
)
def test_verified_takes_one_entry_or_a_list(verified: object) -> None:
    assert problems(verified=verified) == []


@pytest.mark.small
def test_verified_must_be_entries() -> None:
    assert problems(verified="human:a") == [
        "`verified` must be a list of `{by, at}` mappings, or one such mapping"
    ]


@pytest.mark.small
def test_each_verified_entry_is_checked() -> None:
    found = problems(verified=[{"by": "human:a", "at": "2026-12-02"}, "human:b"])
    assert found == ["`verified[1]` must be a mapping with `by` and `at`"]


@pytest.mark.small
def test_the_actor_and_timestamp_of_a_verified_entry_are_checked() -> None:
    found = problems(verified=[{"by": "Jane Doe", "at": "2 December 2026"}])
    assert found == [
        (
            "`verified[0].by` must be an OKF actor (<scheme>:<id> or <producer>/<version>), "
            "got 'Jane Doe'"
        ),
        (
            "`verified[0].at` must be a date (YYYY-MM-DD) or a date-time with an offset, "
            "got '2 December 2026'"
        ),
    ]


@pytest.mark.small
@pytest.mark.parametrize("status", ["final", ["stable"], {"stable": True}])
def test_status_outside_the_three_is_a_finding(status: object) -> None:
    assert problems(status=status) == [
        f"`status` must be one of draft, stable, deprecated, got {status!r}"
    ]


@pytest.mark.small
def test_a_deprecated_page_names_its_successor() -> None:
    assert problems(status="deprecated", superseded_by="successor.md") == []
    assert problems(status="deprecated") == [
        "`status: deprecated` needs `superseded_by`, the page that replaces it"
    ]


@pytest.mark.small
def test_a_successor_needs_status_deprecated() -> None:
    assert problems(status="stable", superseded_by="successor.md") == [
        "`superseded_by` needs `status: deprecated`"
    ]


@pytest.mark.small
@pytest.mark.parametrize(
    "target",
    ["sub/successor.md", "index.md", "log.md", "page.md", "missing.md", ["successor.md"]],
)
def test_the_successor_is_another_page_of_the_bundle(target: object) -> None:
    assert problems(status="deprecated", superseded_by=target) == [
        f"`superseded_by` must be the file name of another page in the bundle, got {target!r}"
    ]


@pytest.mark.small
@pytest.mark.parametrize("sources", [[], "spec", {"id": "spec"}])
def test_sources_is_a_non_empty_list(sources: object) -> None:
    assert problems(sources=sources) == ["`sources` must be a non-empty list"]


@pytest.mark.small
@pytest.mark.parametrize(
    ("entry", "finding"),
    [
        ("spec", "sources[1] must be a mapping with `id`, `resource` and `accessed`"),
        ({"resource": "r", "accessed": "2026-12-01"}, "sources[1] has no `id`"),
        (
            {"id": "spec", "resource": "r", "accessed": "2026-12-01"},
            "sources[1] repeats the id 'spec'",
        ),
        ({"id": "b", "resource": " ", "accessed": "2026-12-01"}, "sources[1] has no `resource`"),
        (
            {"id": "b", "resource": "r", "accessed": "2026-12-01T10:00:00Z"},
            "sources[1] needs `accessed` as a date (YYYY-MM-DD)",
        ),
    ],
)
def test_each_source_has_an_id_a_resource_and_an_accessed_date(entry: object, finding: str) -> None:
    first = {"id": "spec", "resource": "https://example.org", "accessed": "2026-12-01"}
    assert problems(sources=[first, entry]) == [finding]


@pytest.mark.small
def test_frontmatter_is_read_through_a_byte_order_mark_and_windows_line_endings() -> None:
    assert read_frontmatter("﻿---\r\ntitle: A\r\n---\r\nBody\r\n") == {"title": "A"}


@pytest.mark.small
def test_frontmatter_may_close_at_the_end_of_the_file() -> None:
    assert read_frontmatter("---\ntitle: A\n---") == {"title": "A"}


@pytest.mark.small
@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("---\n---\n", "frontmatter must be a mapping"),
        ("---\n- a\n---\n", "frontmatter must be a mapping"),
        ("title: A\n", "no frontmatter block (--- ... ---) at the top"),
        ("---\ntitle: A\n", "no frontmatter block (--- ... ---) at the top"),
        ("---\ntitle: [A\n---\n", "frontmatter is not valid YAML"),
        ("---\nat: !!timestamp 2027-06-01\n---\n", "frontmatter is not valid YAML"),
        ("---\nn: !!int x\n---\n", "frontmatter is not valid YAML"),
        ("---\n? [a]\n: 1\n---\n", "frontmatter is not valid YAML"),  # a key that is no scalar
        (
            "---\nstale_after: 2027-06-01\nstale_after: 2028-06-01\n---\n",
            "frontmatter is not valid YAML",
        ),
        ("---\ngenerated:\n  at: a\n  at: b\n---\n", "frontmatter is not valid YAML"),
    ],
)
def test_frontmatter_that_cannot_be_read_says_why_on_one_line(text: str, message: str) -> None:
    with pytest.raises(
        ValueError, match=r"^" + message.replace("(", r"\(").replace(")", r"\)")
    ) as raised:
        read_frontmatter(text)
    assert "\n" not in str(raised.value)


@pytest.mark.small
def test_a_repeated_key_is_named() -> None:
    with pytest.raises(ValueError, match="repeated key 'stale_after'"):
        read_frontmatter("---\nstale_after: 2027-06-01\nstale_after: 2028-06-01\n---\n")


@pytest.mark.small
@pytest.mark.parametrize("keys", [("1", "1.0"), ("0", "false")])
def test_keys_of_different_types_are_no_repeat(keys: tuple[str, str]) -> None:
    # Python's dict still holds `1` and `1.0` as one key; the point is no finding.
    first, second = keys
    read_frontmatter(f"---\n{first}: a\n{second}: b\n---\n")


@pytest.mark.small
def test_keys_that_yaml_reads_as_equal_are_a_repeat() -> None:
    with pytest.raises(ValueError, match="repeated key 'yes'"):
        read_frontmatter("---\ntrue: 1\nyes: 2\n---\n")


@pytest.mark.small
def test_a_merged_key_may_be_overridden_and_reused() -> None:
    # The anchored mapping is merged first, then built again through its alias.
    text = "---\n<<: &m {<<: {x: 1}, x: 2}\nagain: *m\n---\n"
    assert read_frontmatter(text) == yaml.safe_load(text.strip("-\n"))


@pytest.mark.small
def test_a_bare_equals_sign_is_a_key() -> None:
    assert read_frontmatter("---\n=: 1\n---\n") == {"=": 1}


@pytest.mark.small
def test_frontmatter_nested_too_deep_is_one_finding() -> None:
    with pytest.raises(ValueError, match=r"^frontmatter is not valid YAML"):
        read_frontmatter("---\nx: " + "[" * 2000 + "\n---\n")


@pytest.mark.small
def test_the_summary_is_one_line_whatever_the_values() -> None:
    ref = Reference(path=Path("page.md"), meta=meta(stale_after="2027-06-01\nX: y"))
    assert "\n" not in summary_line(ref, dt.date(2027, 1, 1))


@pytest.mark.small
def test_timestamps_are_read_as_written() -> None:
    text = "---\nday: 2027-06-01\nleap: 2026-12-31T23:59:60Z\nloose: 2027-06-01 10:00:00 +2\n---\n"
    assert read_frontmatter(text) == {
        "day": "2027-06-01",
        "leap": "2026-12-31T23:59:60Z",
        "loose": "2027-06-01 10:00:00 +2",
    }


@pytest.mark.small
@pytest.mark.parametrize(
    ("verified_at", "by", "tier"),
    [
        ("2026-12-01T11:00:00Z", "human:a", "human-reviewed"),
        ("2026-12-01T10:00:00Z", "human:a", "human-reviewed"),  # same instant counts
        ("2026-12-01T11:00:00Z", "process:refute", "machine-confirmed"),
        ("2026-12-01T09:00:00Z", "human:a", "unverified"),  # before generated.at
        ("2026-12-01T11:00:00Z", "Jane Doe", "unverified"),  # no actor
    ],
)
def test_the_trust_tier_counts_only_current_reviews(verified_at: str, by: str, tier: str) -> None:
    data = meta(
        generated={"by": "process:x", "at": "2026-12-01T10:00:00Z"},
        verified=[{"by": by, "at": verified_at}],
    )
    assert Reference(path=Path("page.md"), meta=data).trust_tier == tier


@pytest.mark.small
def test_without_generated_at_no_review_counts() -> None:
    data = meta(generated=None, verified={"by": "human:a", "at": "2026-12-01"})
    assert Reference(path=Path("page.md"), meta=data).trust_tier == "unverified"


@pytest.mark.small
@pytest.mark.parametrize(
    ("stale_after", "today", "stale"),
    [
        ("2027-06-01", dt.date(2027, 5, 31), False),
        ("2027-06-01", dt.date(2027, 6, 1), True),
        ("2027-06-01T23:00:00Z", dt.date(2027, 6, 1), True),  # from the start of that day
        ("2027-06-02T01:00:00+02:00", dt.date(2027, 6, 1), True),  # the UTC day, not the local one
    ],
)
def test_a_page_is_stale_from_the_utc_day_of_stale_after(
    stale_after: str, today: dt.date, *, stale: bool
) -> None:
    ref = Reference(path=Path("page.md"), meta=meta(stale_after=stale_after))
    assert (expiry(ref, today) is not None) is stale


@pytest.mark.small
def test_a_deprecated_page_is_never_stale() -> None:
    data = meta(status="deprecated", stale_after="2020-01-01")
    assert expiry(Reference(path=Path("page.md"), meta=data), dt.date(2027, 1, 1)) is None


@pytest.mark.small
def test_the_summary_line_marks_a_stale_page() -> None:
    ref = Reference(path=Path("page.md"), meta=meta(stale_after="2027-06-01"))
    assert summary_line(ref, dt.date(2027, 6, 1)) == (
        "page.md: status=stable trust=unverified generated='2026-12-01' stale_after='2027-06-01'"
        "  <- RE-RESEARCH: stale since 2027-06-01 (`stale_after`)"
    )


@pytest.fixture
def bundle(tmp_path: Path) -> Path:
    """An empty bundle: index.md and log.md, no page."""
    (tmp_path / "index.md").write_text(INDEX, encoding="utf-8")
    (tmp_path / "log.md").write_text("# Log\n\n## 2026-12-13\n\n- Started.\n", encoding="utf-8")
    return tmp_path


@pytest.mark.medium
def test_an_empty_bundle_passes(bundle: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--root", str(bundle)]) == 0
    assert capsys.readouterr() == ("", "")


@pytest.mark.medium
def test_the_repository_bundle_passes() -> None:
    assert main(["--root", str(REPO_ROOT / DEFAULT_ROOT), "--quiet"]) == 0


@pytest.mark.medium
def test_a_missing_bundle_is_a_finding(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--root", str(tmp_path / "absent")]) == 1
    assert capsys.readouterr().err == f"{tmp_path / 'absent'}: no such directory\n"


@pytest.mark.medium
@pytest.mark.parametrize(
    ("index", "finding"),
    [
        (None, "missing; it declares the bundle's `okf_version`"),
        ("# References\n", "no frontmatter block (--- ... ---) at the top"),
        ("---\nokf_version: 0.3\n---\n", 'must declare `okf_version: "0.3"`'),
        ("---\ntitle: References\n---\n", 'must declare `okf_version: "0.3"`'),
    ],
)
def test_index_declares_the_okf_version(bundle: Path, index: str | None, finding: str) -> None:
    if index is None:
        (bundle / "index.md").unlink()
    else:
        (bundle / "index.md").write_text(index, encoding="utf-8")
    assert bundle_findings(bundle) == [f"{bundle / 'index.md'}: {finding}"]


@pytest.mark.medium
def test_log_headings_are_dates(bundle: Path) -> None:
    log = bundle / "log.md"
    log.write_text(
        "# Log\r\n\r\n## 2026-12-13\r\n\r\n## December\r\n\r\n### Detail\r\n",
        encoding="utf-8",
        newline="",
    )
    assert bundle_findings(bundle) == [f"{log}: heading `## December` is not `## YYYY-MM-DD`"]


@pytest.mark.medium
def test_a_log_that_is_not_utf8_is_a_finding(bundle: Path) -> None:
    log = bundle / "log.md"
    log.write_bytes(b"# Log\n\n## 2026-12-13\n\xff\n")
    assert bundle_findings(bundle) == [f"{log}: not UTF-8 text"]


@pytest.mark.medium
def test_a_file_that_cannot_be_read_is_a_finding(
    bundle: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # No seam: the checker reads files through pathlib, so its read is made to fail.
    (bundle / "page.md").write_text(page_text(meta()), encoding="utf-8")
    read = Path.read_text

    def refuse(path: Path, *args: Any, **kwargs: Any) -> str:  # noqa: ANN401 - pathlib's signature
        if path.parent == bundle:
            raise PermissionError(13, "Permission denied", str(path))
        return read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", refuse)
    assert main(["--root", str(bundle), "--quiet"]) == 1
    assert capsys.readouterr().err.splitlines() == [
        f"{bundle / 'index.md'}: cannot be read: Permission denied",
        f"{bundle / 'log.md'}: cannot be read: Permission denied",
        f"{bundle / 'page.md'}: cannot be read: Permission denied",
    ]


@pytest.mark.medium
def test_a_bundle_without_a_log_passes(bundle: Path) -> None:
    (bundle / "log.md").unlink()
    assert bundle_findings(bundle) == []


@pytest.mark.medium
def test_pages_are_the_md_entries_directly_in_the_root(bundle: Path) -> None:
    (bundle / "page.md").write_text(page_text(meta()), encoding="utf-8")
    (bundle / "notes.txt").write_text("not a page", encoding="utf-8")
    (bundle / "sub").mkdir()
    (bundle / "sub" / "nested.md").write_text("not read", encoding="utf-8")
    assert discover(bundle) == [bundle / "page.md"]


@pytest.mark.medium
def test_a_page_suffix_in_another_case_is_a_finding(
    bundle: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (bundle / "Page.MD").write_text(page_text(meta()), encoding="utf-8")
    assert main(["--root", str(bundle), "--quiet"]) == 1
    assert capsys.readouterr().err == (
        f"{bundle / 'Page.MD'}: reference pages use the lowercase `.md` suffix\n"
    )


@pytest.mark.medium
def test_an_md_entry_that_is_no_file_is_a_finding(
    bundle: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (bundle / "folder.md").mkdir()
    os.mkfifo(bundle / "pipe.md")  # reading it would block
    (bundle / "gone.md").symlink_to(bundle / "missing")
    assert main(["--root", str(bundle), "--quiet"]) == 1
    assert capsys.readouterr().err.splitlines() == [
        f"{bundle / 'folder.md'}: not a regular file",
        f"{bundle / 'gone.md'}: cannot be read: No such file or directory",
        f"{bundle / 'pipe.md'}: not a regular file",
    ]


@pytest.mark.medium
def test_a_bundle_file_that_is_no_file_is_a_finding(bundle: Path) -> None:
    (bundle / "index.md").unlink()
    (bundle / "index.md").symlink_to(bundle / "missing")
    (bundle / "log.md").unlink()
    (bundle / "log.md").mkdir()
    assert bundle_findings(bundle) == [
        f"{bundle / 'index.md'}: cannot be read: No such file or directory",
        f"{bundle / 'log.md'}: not a regular file",
    ]


@pytest.mark.medium
def test_a_bundle_that_cannot_be_listed_is_a_finding(
    bundle: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # No seam: the checker lists the bundle through pathlib, so the listing is made to fail.
    def refuse(path: Path) -> list[Path]:
        raise PermissionError(13, "Permission denied", str(path))

    monkeypatch.setattr(Path, "iterdir", refuse)
    assert main(["--root", str(bundle), "--quiet"]) == 1
    assert capsys.readouterr().err == f"{bundle}: cannot be listed: Permission denied\n"


@pytest.mark.medium
def test_a_file_name_that_is_not_utf8_is_printed_escaped(
    bundle: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    name = os.fsdecode(b"\xff.md")
    (bundle / name).write_text(page_text(meta()), encoding="utf-8")
    assert main(["--root", str(bundle)], today=dt.date(2027, 1, 1)) == 0
    assert capsys.readouterr().out.startswith(f"{bundle}/\\udcff.md: status=stable")


@pytest.mark.medium
def test_main_reports_each_finding_and_fails(
    bundle: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (bundle / "bad.md").write_text(page_text(meta(type="Concept")), encoding="utf-8")
    (bundle / "broken.md").write_text("no frontmatter\n", encoding="utf-8")
    assert main(["--root", str(bundle), "--quiet"]) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.splitlines() == [
        f"{bundle / 'bad.md'}: `type` must be 'Reference', got 'Concept'",
        f"{bundle / 'broken.md'}: no frontmatter block (--- ... ---) at the top",
    ]


@pytest.mark.medium
@pytest.mark.parametrize(("flags", "status"), [([], 0), (["--strict"], 1)])
def test_a_stale_page_fails_only_with_strict(
    bundle: Path, capsys: pytest.CaptureFixture[str], flags: list[str], status: int
) -> None:
    (bundle / "page.md").write_text(page_text(meta(stale_after="2027-06-01")), encoding="utf-8")
    assert main(["--root", str(bundle), *flags], today=dt.date(2027, 6, 1)) == status
    out, err = capsys.readouterr()
    assert "RE-RESEARCH: stale since 2027-06-01" in out
    assert ("stale since" in err) is bool(flags)
