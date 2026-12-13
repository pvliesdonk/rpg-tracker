# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Check that every reference under ``docs/design/reference/`` is dated, sourced and pinned.

A reference records how something outside the repository behaves (a standard,
a vendor API, a file format) so that an agent reads it instead of re-deriving
it from memory. The ``researching-references`` skill says how one is written;
the directory is an Open Knowledge Format (OKF v0.3) bundle, and this script
enforces the part of that contract that can be checked mechanically:

* the YAML frontmatter carries every key in ``REQUIRED_KEYS``; ``type`` is
  ``Reference``; ``generated`` is ``{by, at}`` with an actor and an OKF 0.3
  §5 timestamp; ``stale_after`` is one too. A timestamp is an RFC 3339
  datetime with an explicit offset, or a calendar date (``YYYY-MM-DD``, "the
  start of that day in UTC"); a datetime without an offset is invalid.
  ``status``, when present, is one of OKF's ``draft``, ``stable`` and
  ``deprecated``; ``verified`` is a list of ``{by, at}`` entries, or one such
  mapping, which OKF says to read as a one-element list; a ``superseded_by``
  names a file under the reference root;
* ``sources`` is a non-empty list, each entry with an ``id``, a ``resource``
  and an ``accessed`` calendar date;
* every ``[source: id]`` marker in the body names a declared source, and every
  ``[pins: ...]`` marker names a test that exists: a pytest test
  (``tests/x.py::test_y``) or a Vitest test (``client/x.test.ts::title``);
* the bundle root carries an ``index.md`` declaring ``okf_version``, and a
  ``log.md``, if present, uses ``## YYYY-MM-DD`` headings.

A passed ``stale_after`` is reported in the summary, not failed, unless
``--strict`` is given: staleness is a reason to re-research, and a build must
not turn red on a day nobody changed anything. The comparison is at day
granularity in UTC: a page is stale from the UTC calendar day its
``stale_after`` instant falls in.

Exit status 1 with one line per finding; 0 when clean. ``README.md``,
``index.md`` and ``log.md`` under the reference root are OKF's reserved and
navigation files, not references, and are skipped by the per-page checks.
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

if TYPE_CHECKING:
    from collections.abc import Sequence

DEFAULT_ROOT = Path("docs/design/reference")
SKIPPED_NAMES = frozenset({"README.md", "index.md", "log.md"})
REFERENCE_TYPE = "Reference"
OKF_VERSION = "0.3"
REQUIRED_KEYS: tuple[str, ...] = (
    "type",
    "title",
    "description",
    "subject_version",
    "valid_for",
    "generated",
    "stale_after",
    "sources",
)
STATUSES = frozenset({"draft", "stable", "deprecated"})
MARKER_KINDS = ("source", "observed", "unverified", "pins")

# The closing `---` may end the file, and the block may be empty.
_FRONTMATTER_RE = re.compile(r"\A---\n(?:(?P<yaml>.*?)\n)?---(?:\n(?P<body>.*))?\Z", re.DOTALL)
# A `]` inside a marker's argument (a Vitest title such as `adds [%s]`) is
# written `\]`; any other backslash is kept as written.
_MARKER_RE = re.compile(
    r"\[(?P<kind>source|observed|unverified|pins)(?::(?P<arg>(?:[^\]\\]|\\.)*))?\]"
)
# A pytest pin names a test: a file under tests/, optional Test* classes, and
# a test_* function. Anything else (a helper, production code) would let the
# check certify a claim that no test covers.
_PYTEST_PIN_RE = re.compile(
    r"^(?P<file>tests/[^:\s]+\.py)::(?P<name>(?:Test[A-Za-z0-9_]*::)*test[A-Za-z0-9_]*)$"
)
# A Vitest pin names a test file under client/ and the titles of the
# enclosing describe blocks and the test as written in the source (for
# `.each`, the title before formatting), joined by " > ".
_VITEST_PIN_RE = re.compile(r"^(?P<file>client/[^:\s]+\.test\.(?:ts|js))::(?P<name>.+)$")
_VITEST_NAME_SEPARATOR = " > "
# The callee of a Vitest title: describe, suite, it or test, with modifiers
# such as `.skip` or `.each`, and the arguments of `.each(...)` before the
# call that takes the title. `.each`'s arguments may hold one level of
# parentheses and any brackets, as in `it.each([[1, 2], [3, 4]])`.
# What `_call_end` steps over: comments, string and template literals (with
# their escapes), and the parentheses it counts.
_JS_TOKEN_RE = re.compile(
    r"//[^\n]*|/\*.*?\*/|'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`|[()]",
    re.DOTALL,
)
# Comments, blanked out before titles are looked for, so that a commented-out
# test is not found. String literals are matched first, so that `//` inside a
# string is not taken for a comment.
_JS_COMMENT_RE = re.compile(
    r"(?P<string>'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`)"
    r"|//[^\n]*|/\*.*?\*/",
    re.DOTALL,
)
_TEST_CALL_RE = re.compile(
    r"\b(?:describe|suite|it|test)(?P<modifiers>(?:\.\w+)*)(?:\((?:[^()]|\([^()]*\))*\))?\s*",
    re.DOTALL,
)
# Modifiers that keep a Vitest test or block from running.
_SKIPPING_MODIFIERS = frozenset({"skip", "skipIf", "todo"})
# Several pins in one marker are separated by commas; a comma inside a Vitest
# title does not start a new pin, because a new pin starts with its directory.
_PIN_SEPARATOR_RE = re.compile(r",\s*(?=(?:tests|client)/)")
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
# OKF 0.3 §7: an actor is `<scheme>:<id>` with an opaque id, or
# `<producer>/<version>`; it defines no grammar for either part, so any
# string with a `:` or `/` is one.
_ACTOR_SEPARATORS = (":", "/")
# The date is stripped where it is read: a trailing `\s*` after a lazy capture
# backtracks quadratically on a long run of spaces.
_LOG_HEADING_RE = re.compile(r"^## (?P<date>.*)$", re.MULTILINE)
# The contract spells dates ``YYYY-MM-DD``. ``date.fromisoformat`` also accepts
# the basic (``20270306``) and week (``2027-W10-6``) ISO spellings, which a
# date-only consumer may not, so the text is checked first.
_DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# RFC 3339 §5.6 ``date-time``, the only other form OKF 0.3 §5 admits.
_DATE_TIME_RE = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})"
    r"(?:\.(\d+))?(?:([Zz])|([+-])(\d{2}):(\d{2}))"
)
_LEAP_SECOND = 60


def _is_actor(by: str) -> bool:
    """Tell whether *by* has either OKF actor form."""
    return any(separator in by for separator in _ACTOR_SEPARATORS)


@dataclass(frozen=True)
class Reference:
    """One parsed reference page."""

    path: Path
    meta: dict[str, Any]
    body: str

    @property
    def markers(self) -> tuple[tuple[str, str], ...]:
        """``(kind, argument)`` for every marker in the body, in order.

        HTML comments are skipped first: the page template carries
        marker-shaped examples inside ``<!-- ... -->`` guidance, and those are
        instructions to the writer, not claims.
        """
        visible = _HTML_COMMENT_RE.sub("", self.body)
        return tuple(
            (m.group("kind"), (m.group("arg") or "").replace("\\]", "]").strip())
            for m in _MARKER_RE.finditer(visible)
        )

    def count(self, kind: str) -> int:
        """Count the markers of ``kind`` in the body."""
        return sum(1 for k, _ in self.markers if k == kind)

    @property
    def status(self) -> str:
        """OKF lifecycle status; absent means ``stable``."""
        return str(self.meta.get("status") or "stable")

    @property
    def trust_tier(self) -> str:
        """OKF 0.3 §5.3 trust tier: unverified, machine-confirmed or human-reviewed.

        Only current events count: an ``at`` equal to or later than
        ``generated.at``, or any event when ``generated`` is absent. When
        ``generated`` is present without a usable ``at``, no event is current.
        """
        entries = [
            e
            for e in _verified_entries(self.meta)
            if _is_actor(str(e.get("by") or "")) and _is_current(self.meta, e)
        ]
        if any(str(e["by"]).startswith("human:") for e in entries):
            return "human-reviewed"
        return "machine-confirmed" if entries else "unverified"


def _is_current(meta: dict[str, Any], entry: dict[str, Any]) -> bool:
    """Tell whether a ``verified`` event is current under OKF 0.3 §5.3."""
    generated = meta.get("generated")
    if generated is None or generated in ("", []):
        return True
    since = _as_instant(generated.get("at")) if isinstance(generated, dict) else None
    at = _as_instant(entry.get("at"))
    return since is not None and at is not None and at >= since


def parse_reference(path: Path, text: str) -> Reference:
    """Split ``text`` into frontmatter and body.

    Raises:
        ValueError: when the file has no frontmatter block, the block is not
            valid YAML, or it is not a YAML mapping.
    """
    m = _FRONTMATTER_RE.match(text.replace("\r\n", "\n"))
    if not m:
        message = "no YAML frontmatter block (--- ... ---) at the top"
        raise ValueError(message)
    try:
        meta = yaml.safe_load(m.group("yaml") or "")
    except yaml.YAMLError as exc:
        message = f"frontmatter is not valid YAML: {exc}"
        raise ValueError(message) from exc
    if not isinstance(meta, dict):
        message = "frontmatter must be a YAML mapping"
        raise ValueError(message)  # noqa: TRY004 - reported as a finding, like the other two
    return Reference(path=path, meta=meta, body=m.group("body") or "")


def _as_day(value: object) -> dt.date | None:
    """Read a calendar date only (``YYYY-MM-DD``); a datetime is rejected."""
    if isinstance(value, dt.datetime):
        return None
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and _DAY_RE.match(value):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def _date_time_from_text(text: str) -> dt.datetime | None:
    """Read an RFC 3339 ``date-time`` string as an aware instant, else ``None``.

    A ``time-second`` of 60 (a leap second) names the next second; fraction
    digits past microseconds are dropped.
    """
    match = _DATE_TIME_RE.fullmatch(text)
    if match is None:
        return None
    year, month, day, hour, minute, second = (int(g) for g in match.groups()[:6])
    fraction, zulu, sign, off_hour, off_minute = match.groups()[6:]
    if second > _LEAP_SECOND or int(off_hour or 0) > 23 or int(off_minute or 0) > 59:  # noqa: PLR2004 - clock limits
        return None
    micro = int((fraction or "0")[:6].ljust(6, "0"))
    offset = dt.timedelta(hours=int(off_hour or 0), minutes=int(off_minute or 0))
    zone = dt.UTC if zulu else dt.timezone(offset if sign == "+" else -offset)
    try:
        base = dt.datetime(year, month, day, hour, minute, min(second, 59), micro, zone)
    except ValueError:
        return None
    return base + dt.timedelta(seconds=1) if second == _LEAP_SECOND else base


def _instant_from_text(text: str) -> dt.datetime | None:
    """Read the string half of :func:`_as_instant`: ``YYYY-MM-DD`` or a ``date-time``."""
    if _DAY_RE.match(text):
        try:
            day = dt.date.fromisoformat(text)
        except ValueError:
            return None
        return dt.datetime.combine(day, dt.time.min, tzinfo=dt.UTC)
    return _date_time_from_text(text)


def _as_instant(value: object) -> dt.datetime | None:
    """Read an OKF 0.3 §5 timestamp as an aware instant, or ``None`` when it is not one.

    Accepts a calendar date (midnight UTC) or a datetime with an explicit
    offset: YAML's own datetime, or a string in the RFC 3339 ``date-time``
    form. A datetime without an offset is rejected: OKF 0.3 says it "stays
    invalid" (§13.2).
    """
    if isinstance(value, dt.datetime):
        return value if value.tzinfo is not None else None
    if isinstance(value, dt.date):
        return dt.datetime.combine(value, dt.time.min, tzinfo=dt.UTC)
    return _instant_from_text(value) if isinstance(value, str) else None


def _verified_list(meta: dict[str, Any]) -> list[Any] | None:
    """Read ``verified`` as a list; a bare mapping is a one-element list (OKF §5.2)."""
    value = meta.get("verified")
    if value is None:
        return None
    if isinstance(value, dict):
        return [value]
    return value if isinstance(value, list) else None


def _verified_entries(meta: dict[str, Any]) -> list[dict[str, Any]]:
    value = _verified_list(meta)
    if value is None:
        return []
    return [e for e in value if isinstance(e, dict)]


def _check_keys(ref: Reference) -> list[str]:
    # A key written as `sources:` with nothing after it parses to None, which
    # is as absent as a missing key; report it the same way.
    problems = [f"missing frontmatter key `{k}`" for k in REQUIRED_KEYS if ref.meta.get(k) is None]
    if ref.meta.get("type") is not None and ref.meta["type"] != REFERENCE_TYPE:
        problems.append(f"`type` must be {REFERENCE_TYPE!r}, got {ref.meta['type']!r}")
    stale_after = ref.meta.get("stale_after")
    if stale_after is not None and _as_instant(stale_after) is None:
        problems.append(
            "`stale_after` must be an ISO 8601 datetime with an explicit offset "
            "(YYYY-MM-DDTHH:MM:SS+HH:MM) or a calendar date (YYYY-MM-DD), "
            f"got {ref.meta['stale_after']!r}"
        )
    problems.extend(
        f"`{key}` must not be empty"
        for key in ("title", "description", "subject_version", "valid_for")
        if key in ref.meta and not str(ref.meta[key]).strip()
    )
    return problems


def _check_actor_entry(label: str, entry: object) -> list[str]:
    """Check the ``{by, at}`` shape shared by ``generated`` and each ``verified`` entry."""
    if not isinstance(entry, dict):
        return [f"`{label}` must be a mapping with `by` and `at`"]
    problems: list[str] = []
    by = str(entry.get("by") or "")
    if not _is_actor(by):
        problems.append(
            f"`{label}.by` must follow the OKF actor convention "
            f"(<scheme>:<id> or <producer>/<version>), got {by!r}"
        )
    if _as_instant(entry.get("at")) is None:
        problems.append(
            f"`{label}.at` must be an ISO 8601 datetime with an explicit offset "
            f"or a calendar date (YYYY-MM-DD), got {entry.get('at')!r}"
        )
    return problems


def _check_trust(ref: Reference) -> list[str]:
    problems: list[str] = []
    if ref.meta.get("generated") is not None:
        problems += _check_actor_entry("generated", ref.meta["generated"])
    if ref.meta.get("verified") is None:
        return problems
    value = _verified_list(ref.meta)
    if value is None:
        return [
            *problems,
            "`verified` must be a list of `{by, at}` mappings, or one such mapping",
        ]
    for i, entry in enumerate(value):
        problems += _check_actor_entry(f"verified[{i}]", entry)
    return problems


def _check_status(ref: Reference, root: Path) -> list[str]:
    status = ref.meta.get("status")
    if status is not None and (not isinstance(status, str) or status not in STATUSES):
        return [f"`status` must be one of {sorted(STATUSES)}, got {status!r}"]
    target = ref.meta.get("superseded_by")
    if target is None:
        if status == "deprecated":
            return [
                (
                    "`status: deprecated` requires `superseded_by: <file under the reference "
                    "root>`; a deprecated page with no successor is re-researched, not retired"
                )
            ]
        return []
    return _check_successor(str(target), status, root)


def _check_successor(target: str, status: object, root: Path) -> list[str]:
    resolved = (root / target).resolve()
    if not resolved.is_relative_to(root.resolve()):
        return [f"`superseded_by` names {target!r}, which is outside {root}"]
    if not resolved.is_file():
        return [f"`superseded_by` names {target!r}, which does not exist under {root}"]
    if status != "deprecated":
        return ["`superseded_by` is only meaningful with `status: deprecated`"]
    return []


def _check_sources(ref: Reference) -> tuple[list[str], set[str]]:
    sources = ref.meta.get("sources")
    if not isinstance(sources, list) or not sources:
        return ["`sources` must be a non-empty list"], set()
    problems: list[str] = []
    ids: set[str] = set()
    for i, entry in enumerate(sources):
        if not isinstance(entry, dict):
            problems.append(
                f"sources[{i}] must be a mapping with id, resource, accessed (title recommended)"
            )
            continue
        sid = str(entry.get("id") or "").strip()
        if not sid:
            problems.append(f"sources[{i}] has no `id`")
        elif sid in ids:
            problems.append(f"sources[{i}] duplicates id {sid!r}")
        else:
            ids.add(sid)
        if not str(entry.get("resource") or "").strip():
            problems.append(f"sources[{i}] ({sid or '?'}) has no `resource` (OKF's URI field)")
        if _as_day(entry.get("accessed")) is None:
            problems.append(
                f"sources[{i}] ({sid or '?'}) needs a calendar `accessed` date (YYYY-MM-DD)"
            )
    return problems, ids


def _check_markers(ref: Reference, source_ids: set[str], repo_root: Path) -> list[str]:
    problems: list[str] = []
    for kind, arg in ref.markers:
        if kind == "source":
            if not arg:
                problems.append("`[source]` marker without a source id")
            elif arg not in source_ids:
                problems.append(f"`[source: {arg}]` names no declared source")
        elif kind == "observed" and not arg:
            problems.append(
                "`[observed]` marker without its evidence: say what was run or which fixture"
            )
        elif kind == "pins":
            if not arg:
                problems.append("`[pins]` marker without a test id")
            pins = (pin.strip() for pin in _PIN_SEPARATOR_RE.split(arg))
            problems.extend(check_pin(pin, repo_root) for pin in pins if pin)
    if ref.count("source") == 0 and ref.count("observed") == 0:
        problems.append(
            "no `[source: id]` or `[observed: how]` claim at all: this is memory, not a reference"
        )
    return [p for p in problems if p]


def check_pin(pin: str, repo_root: Path) -> str:
    """Check that one pin names a test that exists; return the finding, or "" when it does."""
    if m := _PYTEST_PIN_RE.match(pin):
        return _check_pytest_pin(pin, m.group("file"), m.group("name"), repo_root)
    if m := _VITEST_PIN_RE.match(pin):
        return _check_vitest_pin(pin, m.group("file"), m.group("name"), repo_root)
    return (
        f"`[pins: {pin}]` is neither a pytest test (tests/file.py::test_name, optionally "
        "tests/file.py::TestClass::test_name) nor a Vitest test "
        "(client/file.test.ts::describe title > test title)"
    )


def _test_file(pin: str, file: str, directory: str, repo_root: Path) -> tuple[Path | None, str]:
    """Resolve a pin's file inside ``directory``; the second item is the finding."""
    path = repo_root / file
    if not path.resolve().is_relative_to((repo_root / directory).resolve()):
        return None, f"`[pins: {pin}]` names a path that resolves outside {directory}/"
    if not path.is_file():
        return None, f"`[pins: {pin}]` names {file}, which does not exist"
    return path, ""


def _check_pytest_pin(pin: str, file: str, qualname: str, repo_root: Path) -> str:
    path, problem = _test_file(pin, file, "tests", repo_root)
    if path is None:
        return problem
    match _defined(path.read_text(encoding="utf-8"), qualname.split("::")):
        case "missing":
            return f"`[pins: {pin}]` names {qualname!r}, which is not defined in {file}"
        case "skipped":
            return f"`[pins: {pin}]` names {qualname!r}, which is marked to be skipped in {file}"
    return ""


def _check_vitest_pin(pin: str, file: str, name: str, repo_root: Path) -> str:
    path, problem = _test_file(pin, file, "client", repo_root)
    if path is None:
        return problem
    source = path.read_text(encoding="utf-8")
    titles = [title.strip() for title in name.split(_VITEST_NAME_SEPARATOR)]
    problem_at = _first_problem(source, titles)
    if problem_at is None:
        return ""
    index, skipped = problem_at
    if skipped:
        return f"`[pins: {pin}]` names {titles[index]!r}, which is skipped in {file}"
    where = f" inside {titles[index - 1]!r}" if index else ""
    return (
        f"`[pins: {pin}]` names {titles[index]!r}, which is not the title of a describe "
        f"block or test{where} in {file}"
    )


def _first_problem(source: str, titles: list[str]) -> tuple[int, bool] | None:
    """Find the first title that is missing or skipped; ``None`` when every one holds.

    Each title after the first is looked for only inside the call the title
    before it opens, so ``outer > inner`` holds only when ``inner`` is a test
    or block inside the ``outer`` block. The result is the title's index and
    whether it was found but skipped (``.skip``, ``.skipIf``, ``.todo``).
    """
    source = _JS_COMMENT_RE.sub(lambda m: m.group("string") or " " * len(m.group()), source)
    start, end = 0, len(source)
    for index, title in enumerate(titles):
        match = _title_call(title).search(source, start, end)
        if match is None:
            return index, False
        if _SKIPPING_MODIFIERS & set(match.group("modifiers").split(".")):
            return index, True
        start, end = match.end(), _call_end(source, match.start("open"))
    return None


def _title_call(title: str) -> re.Pattern[str]:
    """Match a describe, suite, it or test call that opens with ``title``.

    The title is the string literal that opens its call: ``it('title', ...)``,
    ``it.skip('title', ...)``, or ``it.each(cases)('title', ...)``. Inside the
    literal, its own quote and a backslash may be escaped with a backslash.
    """
    literals = []
    for quote in ("'", '"', "`"):
        body = "".join(rf"\\{re.escape(c)}" if c in (quote, "\\") else re.escape(c) for c in title)
        literals.append(f"{quote}{body}{quote}")
    return re.compile(rf"{_TEST_CALL_RE.pattern}(?P<open>\()\s*(?:{'|'.join(literals)})")


def _call_end(source: str, open_paren: int) -> int:
    """Return the index of the parenthesis that closes the one at ``open_paren``.

    String literals and comments are skipped, so a parenthesis inside them
    does not count; an unclosed call runs to the end of the source.
    """
    depth = 0
    for token in _JS_TOKEN_RE.finditer(source, open_paren):
        if token.group() == "(":
            depth += 1
        elif token.group() == ")":
            depth -= 1
            if depth == 0:
                return token.start()
    return len(source)


def _defined(source: str, parts: list[str]) -> str:
    """Find ``Class::...::function`` in ``source`` with that nesting.

    Returns "missing" when it is not there, "skipped" when it, a class around
    it or the module is marked ``skip`` or ``skipif``, and "" otherwise.
    """
    try:
        module = ast.parse(source)
    except SyntaxError:
        return "missing"
    skipped = any(_skips_module(n) for n in module.body)
    body: list[ast.stmt] = module.body
    for part in parts[:-1]:
        classes = [n for n in body if isinstance(n, ast.ClassDef) and n.name == part]
        if not classes:
            return "missing"
        skipped = (
            skipped
            or _skips(classes[0].decorator_list)
            or any(_skips_module(n) for n in classes[0].body)
        )
        body = classes[0].body
    functions = [
        n
        for n in body
        if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef) and n.name == parts[-1]
    ]
    if not functions:
        return "missing"
    return "skipped" if skipped or _skips(functions[0].decorator_list) else ""


def _skips(marks: list[ast.expr]) -> bool:
    """Tell whether one of ``marks`` is ``pytest.mark.skip`` or ``skipif``, called or not.

    ``mark.skip``, after ``from pytest import mark``, counts too.
    """
    for mark in marks:
        target = mark.func if isinstance(mark, ast.Call) else mark
        if (
            isinstance(target, ast.Attribute)
            and target.attr in {"skip", "skipif"}
            and (
                (isinstance(target.value, ast.Attribute) and target.value.attr == "mark")
                or (isinstance(target.value, ast.Name) and target.value.id == "mark")
            )
        ):
            return True
    return False


def _skips_module(statement: ast.stmt) -> bool:
    """Tell whether ``statement`` sets ``pytestmark`` to a skip mark, or a list holding one.

    Used for a module's and a class's body; an annotated assignment counts.
    """
    if isinstance(statement, ast.Assign):
        targets, value = statement.targets, statement.value
    elif isinstance(statement, ast.AnnAssign) and statement.value is not None:
        targets, value = [statement.target], statement.value
    else:
        return False
    if not any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in targets):
        return False
    return _skips(list(value.elts) if isinstance(value, ast.List | ast.Tuple) else [value])


def findings(ref: Reference, *, repo_root: Path, root: Path) -> list[str]:
    """List the contract violations of one reference, each prefixed with its path."""
    problems = _check_keys(ref)
    problems += _check_trust(ref)
    problems += _check_status(ref, root)
    source_problems, ids = _check_sources(ref)
    problems += source_problems
    problems += _check_markers(ref, ids, repo_root)
    return [f"{ref.path}: {p}" for p in problems]


def _declared_okf_version(index: Path) -> object | None:
    """Read the root ``index.md``'s ``okf_version``; ``None`` when unreadable."""
    m = _FRONTMATTER_RE.match(index.read_text(encoding="utf-8").replace("\r\n", "\n"))
    if not m:
        return None
    try:
        meta = yaml.safe_load(m.group("yaml") or "")
    except yaml.YAMLError:
        return None
    return meta.get("okf_version", "") if isinstance(meta, dict) else None


def bundle_findings(root: Path) -> list[str]:
    """List the bundle-level violations: the root ``index.md`` marker and ``log.md`` headings."""
    if not discover(root):
        return []
    problems: list[str] = []
    index = root / "index.md"
    if not index.is_file():
        problems.append(f"{index}: missing; an OKF bundle root declares `okf_version` there")
    else:
        declared = _declared_okf_version(index)
        if declared is None:
            problems.append(f"{index}: frontmatter is missing or not valid YAML")
        elif str(declared) != OKF_VERSION:
            problems.append(
                f'{index}: must declare `okf_version: "{OKF_VERSION}"` in its frontmatter'
            )
    log = root / "log.md"
    if log.is_file():
        for hm in _LOG_HEADING_RE.finditer(log.read_text(encoding="utf-8")):
            date = hm.group("date").strip()
            if _as_day(date) is None:
                problems.append(f"{log}: heading `## {date}` is not a `## YYYY-MM-DD` date")
    return problems


def expiry(ref: Reference, today: dt.date) -> str | None:
    """Say why the reference should be re-researched, or return ``None`` if it is current."""
    if ref.status == "deprecated":
        return None
    stale_after = _as_instant(ref.meta.get("stale_after"))
    if stale_after is None:
        return None
    # Day granularity, in UTC: stale from the calendar day the instant falls
    # in. A check that runs once a day cannot do better than the day, and
    # this errs towards early rather than a day late.
    stale_day = stale_after.astimezone(dt.UTC).date()
    if today >= stale_day:
        # A bare date reports as the date; an instant reports in canonical
        # ISO form (a YAML-parsed ``Z`` comes back as ``+00:00``).
        raw = ref.meta.get("stale_after")
        spelt = stale_day.isoformat() if _as_day(raw) else stale_after.isoformat()
        return f"stale since {spelt} (`stale_after`)"
    return None


def discover(root: Path) -> list[Path]:
    """List the reference pages under ``root`` (none when it is absent), reserved files skipped."""
    if not root.is_dir():
        return []
    return sorted(p for p in root.glob("*.md") if p.name not in SKIPPED_NAMES)


def load(path: Path) -> tuple[Reference | None, str | None]:
    """Parse ``path``; the second item is the finding when parsing fails."""
    try:
        return parse_reference(path, path.read_text(encoding="utf-8")), None
    except ValueError as exc:
        return None, f"{path}: {exc}"


def summary_line(ref: Reference, today: dt.date) -> str:
    """Write one report line: status, trust, dates, marker counts, expiry reason."""
    meta = ref.meta
    generated: dict[str, Any] = meta["generated"] if isinstance(meta.get("generated"), dict) else {}
    counts = ", ".join(f"{ref.count(k)} {k}" for k in MARKER_KINDS)
    line = (
        f"{ref.path}: status={ref.status} trust={ref.trust_tier} "
        f"subject_version={meta.get('subject_version')} valid_for={meta.get('valid_for')!s} "
        f"generated={generated.get('at')} stale_after={meta.get('stale_after')} [{counts}]"
    )
    reason = expiry(ref, today)
    return f"{line}  <- RE-RESEARCH: {reason}" if reason else line


def main(argv: Sequence[str] | None = None, *, today: dt.date | None = None) -> int:
    """Check the reference bundle; see the module docstring for the contract.

    Args:
        argv: The arguments; the process's own when omitted.
        today: The UTC calendar day to judge staleness on; today's when omitted.

    Returns:
        0 when every page holds the contract, 1 when one does not.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n", maxsplit=1)[0])
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help="reference directory (default: docs/design/reference)",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path.cwd(),
        help="repository root that `[pins: ...]` paths are relative to",
    )
    parser.add_argument(
        "--strict", action="store_true", help="also fail on a passed stale_after date"
    )
    parser.add_argument(
        "--quiet", action="store_true", help="print findings only, no per-reference summary"
    )
    args = parser.parse_args(argv)
    # The UTC calendar day, to match how ``expiry`` reads ``stale_after``.
    day = today or dt.datetime.now(dt.UTC).date()

    problems: list[str] = bundle_findings(args.root)
    for path in discover(args.root):
        ref, problem = load(path)
        if ref is None:
            problems.append(problem or f"{path}: unreadable")
            continue
        problems += findings(ref, repo_root=args.repo_root, root=args.root)
        reason = expiry(ref, day)
        if args.strict and reason:
            problems.append(f"{path}: {reason}")
        if not args.quiet:
            sys.stdout.write(summary_line(ref, day) + "\n")
    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
