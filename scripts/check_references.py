# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Check the reference pages, their frontmatter and markers, and the bundle that holds them.

A reference page records how something outside the repository behaves. The
pages live directly in ``docs/design/reference/``, an Open Knowledge Format
(OKF 0.3) bundle; files in its subdirectories are not read. ``index.md`` and
``log.md`` there are the bundle's own files, not pages.

For the bundle, this script checks that:

* the directory exists;
* ``index.md`` exists and its frontmatter declares ``okf_version: "0.3"``;
* every line of ``log.md`` that starts with ``## ``, if that file exists, is
  a date heading (``## YYYY-MM-DD``). Fenced code blocks are not skipped: a
  ``## `` line inside one counts too.

For each page, it checks that the frontmatter:

* is a YAML mapping between two ``---`` lines at the top of the file, with no
  key repeated;
* has a value for every key in ``REQUIRED_KEYS``; a key with no value counts
  as missing;
* has ``type: Reference``, and non-blank text in ``title``, ``description``,
  ``subject_version`` and ``valid_for``;
* has ``generated`` as ``{by, at}``, and ``verified``, when present, as a list
  of ``{by, at}`` or one such mapping. A ``by`` is an OKF actor: text with a
  ``:`` (``<scheme>:<id>``) or a ``/`` (``<producer>/<version>``). An ``at``
  is a timestamp;
* has a timestamp in ``stale_after``. A timestamp is a calendar date
  (``YYYY-MM-DD``, the start of that day in UTC) or an RFC 3339 date-time
  with an offset; a date-time without one is refused. Timestamps are checked
  as written: YAML's own timestamp type is not used, so a quoted and an
  unquoted value read the same, and a ``!!timestamp`` tag is refused;
* has ``status``, when present, as one of ``draft``, ``stable`` or
  ``deprecated``; ``deprecated`` needs ``superseded_by``, and
  ``superseded_by`` needs ``deprecated``. ``superseded_by`` names another page
  of the bundle by its file name;
* has ``sources`` as a non-empty list of mappings, each with a unique ``id``,
  a ``resource`` and an ``accessed`` calendar date.

In each page's body, it checks the markers:

* ``[source: id]`` names the ``id`` of an entry in ``sources``;
* ``[observed: how]`` says how the behaviour was seen; a bare ``[observed]``
  is a finding;
* ``[unverified]`` and ``[unverified: why]`` are markers too, with nothing to
  check;
* ``[pins: tests/<path>/test_<file>.py::test_<name>]`` names a pytest test:
  a function ``test_*`` defined at the top level of a ``test_*.py`` file
  under ``tests/``, read from ``--repo-root``. Several pins are separated by
  commas. Whether the test is skipped is not checked.

A marker followed by ``(``, or by a label in brackets that is no marker, is a
link; a marker with no argument that starts a line (indented at most three
spaces) and is followed by ``:`` is a link definition. Neither is read. A
marker that starts inside a fenced code block, a code span or an HTML comment
is not read; the body is scanned from the top, and whichever of the three
opens first runs to its end. A fenced block opens on a line that starts, after
any indent, with three or more backticks or tildes, and closes at a line of at
least as many of the same. A fenced block or comment that is not closed runs
to the end of the page. A code span runs from a run of backticks not preceded
by a backslash to the next run of the same length in its paragraph.

A page whose ``stale_after`` day (in UTC) has come is marked ``RE-RESEARCH``
in its summary line, and fails the run only with ``--strict``. Without
``--quiet``, each page whose frontmatter can be read prints one summary line
on stdout: status, trust tier, dates.

A file that cannot be read, or is not UTF-8 text, is a finding too.

Exit status 1 with one line per finding on stderr; 0 when there is none.
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

DEFAULT_ROOT = Path("docs/design/reference")
BUNDLE_FILES = frozenset({"index.md", "log.md"})
OKF_VERSION = "0.3"
REFERENCE_TYPE = "Reference"
REQUIRED_KEYS = (
    "type",
    "title",
    "description",
    "subject_version",
    "valid_for",
    "generated",
    "stale_after",
    "sources",
)
TEXT_KEYS = ("title", "description", "subject_version", "valid_for")
STATUSES = ("draft", "stable", "deprecated")

# The closing `---` may end the file, and the block between may be empty.
_FRONTMATTER_RE = re.compile(r"\A---\n(?:(?P<yaml>.*?)\n)?---(?:\n(?P<body>.*))?\Z", re.DOTALL)
_MARKER_RE = re.compile(
    r"\[(?P<kind>source|observed|unverified|pins)(?::(?P<arg>[^\]]*))?\]"
    # Not a link: followed by `(`, or by a label in brackets that is no marker.
    r"(?!\()(?!\[(?!(?:source|observed|unverified|pins)[:\]]))"
)
# A link definition: a bare marker that starts a line, indented at most 3 spaces.
_LINK_DEFINITION_RE = re.compile(r"(?:\A|(?<=\n)) {0,3}$")
# Where markers are not read: a fenced block, an HTML comment, or a code span
# (any text but a blank line between two runs of backticks of the same length).
_CODE_RE = re.compile(
    r"^[ \t]*(?P<fence>(?P<char>[`~])(?P=char){2,}).*?"
    r"(?:^[ \t]*(?P=fence)(?P=char)*[ \t]*$|\Z)"
    r"|<!--.*?(?:-->|\Z)"
    r"|(?<![`\\])(?P<ticks>`+)(?!`)(?:[^\n]|\n(?![ \t]*\n))+?(?<!`)(?P=ticks)(?!`)",
    re.DOTALL | re.MULTILINE,
)
_PIN_RE = re.compile(r"(?P<file>tests/(?:[^/\s:]+/)*test_[^/\s:]*\.py)::(?P<name>test_\w*)")
_LOG_HEADING_RE = re.compile(r"^## (?P<date>.*)$", re.MULTILINE)
_DAY_RE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)
# RFC 3339 date-time, the only other timestamp OKF 0.3 admits.
_DATE_TIME_RE = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})"
    r"(?:\.(\d+))?(?:([Zz])|([+-])(\d{2}):(\d{2}))",
    re.ASCII,
)


class _Loader(yaml.SafeLoader):
    """YAML's safe loader without its timestamp type, and refusing a repeated key.

    A timestamp stays the text written. PyYAML keeps the last of two equal
    keys and drops the first without a word; this loader raises instead. Keys
    are compared as YAML reads them, value and type: ``yes`` and ``true`` are
    the same key, ``1`` and ``1.0`` are not (a Python dict still holds them as
    one).
    Keys brought in by a merge (``<<``) may be overridden, as YAML allows.
    """

    def __init__(self, stream: str) -> None:
        super().__init__(stream)
        self._checked: set[int] = set()

    def flatten_mapping(self, node: yaml.MappingNode) -> None:
        # Each mapping is checked the first time it is seen, before a merge
        # rewrites it to hold the merged keys beside its own.
        if id(node) not in self._checked:
            self._checked.add(id(node))
            # By type as well: `1` and `1.0`, or `0` and `false`, are equal in
            # Python but different keys in YAML.
            seen: set[tuple[type, object]] = set()
            for key_node, _ in node.value:
                if key_node.tag == _MERGE_TAG or not isinstance(key_node, yaml.ScalarNode):
                    continue
                if key_node.tag == _VALUE_TAG:  # a bare `=`, which YAML reads as text
                    key: tuple[type, object] = (str, key_node.value)
                else:
                    key = (type(value := self.construct_object(key_node)), value)
                if key in seen:
                    msg = f"repeated key {key_node.value!r}"
                    raise yaml.constructor.ConstructorError(None, None, msg, key_node.start_mark)
                seen.add(key)
        super().flatten_mapping(node)


_MERGE_TAG = "tag:yaml.org,2002:merge"
_VALUE_TAG = "tag:yaml.org,2002:value"
_TIMESTAMP_TAG = "tag:yaml.org,2002:timestamp"
_Loader.yaml_implicit_resolvers = {
    first: [(tag, regex) for tag, regex in resolvers if tag != _TIMESTAMP_TAG]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
_Loader.yaml_constructors = {
    tag: constructor
    for tag, constructor in yaml.SafeLoader.yaml_constructors.items()
    if tag != _TIMESTAMP_TAG
}


def _normalise(text: str) -> str:
    """``text`` without a byte-order mark, with Windows line endings made line feeds."""
    return text.removeprefix("\ufeff").replace("\r\n", "\n")


def read_text(path: Path) -> str:
    """The text of ``path``.

    Raises:
        ValueError: when the file is no regular file, cannot be read, or is
            not UTF-8 text, with the reason on one line.
    """
    # A FIFO or a device would block the read or never end it.
    if path.exists() and not path.is_file():
        msg = "not a regular file"
        raise ValueError(msg)
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        msg = "not UTF-8 text"
        raise ValueError(msg) from None
    except OSError as exc:
        msg = f"cannot be read: {exc.strerror or exc}"
        raise ValueError(msg) from exc


def read_page(text: str) -> tuple[dict[str, Any], str]:
    """The frontmatter of ``text`` as a mapping, and the body after it.

    A byte-order mark is dropped and Windows line endings are read as line feeds.

    Raises:
        ValueError: when there is no frontmatter block, it is not valid YAML,
            or it is not a mapping.
    """
    match = _FRONTMATTER_RE.match(_normalise(text))
    if match is None:
        msg = "no frontmatter block (--- ... ---) at the top"
        raise ValueError(msg)
    try:
        meta = yaml.load(match.group("yaml") or "", Loader=_Loader)  # noqa: S506 - a safe loader
    except (yaml.YAMLError, ValueError, RecursionError) as exc:
        # On one line: PyYAML's messages span several.
        msg = f"frontmatter is not valid YAML: {' '.join(str(exc).split())}"
        raise ValueError(msg) from exc
    if not isinstance(meta, dict):
        msg = "frontmatter must be a mapping"
        raise ValueError(msg)  # noqa: TRY004 - one error type for every unreadable page
    return meta, match.group("body") or ""


def read_frontmatter(text: str) -> dict[str, Any]:
    """The frontmatter of ``text`` as a mapping; see ``read_page``."""
    return read_page(text)[0]


def as_day(value: object) -> dt.date | None:
    """A calendar date written ``YYYY-MM-DD``, else ``None``."""
    if isinstance(value, str) and _DAY_RE.fullmatch(value):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def _date_time(text: str) -> dt.datetime | None:
    """An RFC 3339 date-time as an instant in UTC; a leap second names the next second.

    ``None`` when it is no date-time, or when it falls outside the years 1 to 9999.
    """
    match = _DATE_TIME_RE.fullmatch(text)
    if match is None:
        return None
    year, month, day, hour, minute, second = (int(g) for g in match.groups()[:6])
    fraction, zulu, sign, off_hour, off_minute = match.groups()[6:]
    if second > 60 or int(off_hour or 0) > 23 or int(off_minute or 0) > 59:  # noqa: PLR2004 - RFC 3339 field limits
        return None
    micro = int((fraction or "0")[:6].ljust(6, "0"))
    offset = dt.timedelta(hours=int(off_hour or 0), minutes=int(off_minute or 0))
    zone = dt.UTC if zulu else dt.timezone(offset if sign == "+" else -offset)
    try:
        base = dt.datetime(year, month, day, hour, minute, min(second, 59), micro, zone)
        if second == 60:  # noqa: PLR2004 - a leap second
            base += dt.timedelta(seconds=1)
        return base.astimezone(dt.UTC)
    except ValueError, OverflowError:
        return None


def as_instant(value: object) -> dt.datetime | None:
    """An OKF timestamp as an instant in UTC, else ``None``. A date is midnight UTC."""
    day = as_day(value)
    if day is not None:
        return dt.datetime.combine(day, dt.time.min, tzinfo=dt.UTC)
    return _date_time(value) if isinstance(value, str) else None


def _is_actor(value: object) -> bool:
    return isinstance(value, str) and (":" in value or "/" in value)


def _verified(meta: dict[str, Any]) -> list[Any] | None:
    """``verified`` as a list (one mapping is a list of one); ``None`` when it is neither."""
    value = meta.get("verified")
    if isinstance(value, dict):
        return [value]
    return value if isinstance(value, list) else None


@dataclass(frozen=True)
class Reference:
    """One reference page: its path, its frontmatter and its body."""

    path: Path
    meta: dict[str, Any]
    body: str = ""

    @property
    def status(self) -> str:
        """The page's status; absent (or not text) reads as ``stable``."""
        status = self.meta.get("status")
        return status if isinstance(status, str) else "stable"

    @property
    def trust_tier(self) -> str:
        """OKF 0.3 trust tier: ``human-reviewed``, ``machine-confirmed`` or ``unverified``.

        Only a ``verified`` entry with an actor and an ``at`` no earlier than
        ``generated.at`` counts.
        """
        generated = self.meta.get("generated")
        since = as_instant(generated.get("at")) if isinstance(generated, dict) else None
        current = [
            entry["by"]
            for entry in _verified(self.meta) or []
            if isinstance(entry, dict)
            and _is_actor(entry.get("by"))
            and since is not None
            and (at := as_instant(entry.get("at"))) is not None
            and at >= since
        ]
        if any(by.startswith("human:") for by in current):
            return "human-reviewed"
        return "machine-confirmed" if current else "unverified"


def _check_keys(meta: dict[str, Any]) -> list[str]:
    problems = [
        f"missing frontmatter key `{key}`" for key in REQUIRED_KEYS if meta.get(key) is None
    ]
    if meta.get("type") not in (None, REFERENCE_TYPE):
        problems.append(f"`type` must be {REFERENCE_TYPE!r}, got {meta['type']!r}")
    problems += [
        f"`{key}` must be text that is not blank"
        for key in TEXT_KEYS
        if meta.get(key) is not None and not (isinstance(meta[key], str) and meta[key].strip())
    ]
    if meta.get("stale_after") is not None and as_instant(meta["stale_after"]) is None:
        problems.append(
            "`stale_after` must be a date (YYYY-MM-DD) or a date-time with an offset, "
            f"got {meta['stale_after']!r}"
        )
    return problems


def _check_actor_entry(label: str, entry: object) -> list[str]:
    if not isinstance(entry, dict):
        return [f"`{label}` must be a mapping with `by` and `at`"]
    problems = []
    if not _is_actor(entry.get("by")):
        problems.append(
            f"`{label}.by` must be an OKF actor (<scheme>:<id> or <producer>/<version>), "
            f"got {entry.get('by')!r}"
        )
    if as_instant(entry.get("at")) is None:
        problems.append(
            f"`{label}.at` must be a date (YYYY-MM-DD) or a date-time with an offset, "
            f"got {entry.get('at')!r}"
        )
    return problems


def _check_trust(meta: dict[str, Any]) -> list[str]:
    problems = []
    if meta.get("generated") is not None:
        problems += _check_actor_entry("generated", meta["generated"])
    if meta.get("verified") is None:
        return problems
    entries = _verified(meta)
    if entries is None:
        return [*problems, "`verified` must be a list of `{by, at}` mappings, or one such mapping"]
    for i, entry in enumerate(entries):
        problems += _check_actor_entry(f"verified[{i}]", entry)
    return problems


def _check_status(ref: Reference, pages: frozenset[str]) -> list[str]:
    status = ref.meta.get("status")
    if status is not None and status not in STATUSES:
        return [f"`status` must be one of {', '.join(STATUSES)}, got {status!r}"]
    target = ref.meta.get("superseded_by")
    if target is None:
        if status == "deprecated":
            return ["`status: deprecated` needs `superseded_by`, the page that replaces it"]
        return []
    if not isinstance(target, str) or target == ref.path.name or target not in pages:
        return [
            f"`superseded_by` must be the file name of another page in the bundle, got {target!r}"
        ]
    if status != "deprecated":
        return ["`superseded_by` needs `status: deprecated`"]
    return []


def _check_sources(meta: dict[str, Any]) -> list[str]:
    sources = meta.get("sources")
    if sources is None:
        return []  # reported as a missing key
    if not isinstance(sources, list) or not sources:
        return ["`sources` must be a non-empty list"]
    problems = []
    ids: set[str] = set()
    for i, entry in enumerate(sources):
        if not isinstance(entry, dict):
            problems.append(f"sources[{i}] must be a mapping with `id`, `resource` and `accessed`")
            continue
        sid = entry.get("id")
        if not (isinstance(sid, str) and sid.strip()):
            problems.append(f"sources[{i}] has no `id`")
        elif sid in ids:
            problems.append(f"sources[{i}] repeats the id {sid!r}")
        else:
            ids.add(sid)
        resource = entry.get("resource")
        if not (isinstance(resource, str) and resource.strip()):
            problems.append(f"sources[{i}] has no `resource`")
        if as_day(entry.get("accessed")) is None:
            problems.append(f"sources[{i}] needs `accessed` as a date (YYYY-MM-DD)")
    return problems


def markers(body: str) -> list[tuple[str, str]]:
    """``(kind, argument)`` of each marker in ``body``, outside code and HTML comments."""
    hidden = [match.span() for match in _CODE_RE.finditer(body)]
    return [
        (m["kind"], (m["arg"] or "").strip())
        for m in _MARKER_RE.finditer(body)
        if not any(start <= m.start() < end for start, end in hidden)
        and not (
            m["arg"] is None
            and body.startswith(":", m.end())
            and _LINK_DEFINITION_RE.search(body, 0, m.start())
        )
    ]


def defines(source: str | bytes, name: str) -> bool:
    """Whether Python ``source`` defines a function ``name`` at its top level."""
    try:
        tree = ast.parse(source)
    except SyntaxError, ValueError:
        return False
    return any(
        isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name == name
        for node in tree.body
    )


def _check_pin(pin: str, repo_root: Path) -> str | None:
    match = _PIN_RE.fullmatch(pin)
    if match is None:
        return f"`[pins: {pin}]` must name a test as tests/<path>/test_<file>.py::test_<name>"
    path = repo_root / match["file"]
    if not path.resolve().is_relative_to((repo_root / "tests").resolve()):
        return f"`[pins: {pin}]` names a file outside tests/"
    if not path.is_file():
        return f"`[pins: {pin}]` names {match['file']}, which does not exist"
    if not defines(path.read_bytes(), match["name"]):
        return (
            f"`[pins: {pin}]` names no function `{match['name']}` "
            f"defined at the top level of {match['file']}"
        )
    return None


def _check_markers(ref: Reference, repo_root: Path) -> list[str]:
    sources = ref.meta.get("sources")
    ids = {
        entry["id"]
        for entry in (sources if isinstance(sources, list) else [])
        if isinstance(entry, dict) and isinstance(entry.get("id"), str)
    }
    problems = []
    for kind, arg in markers(ref.body):
        if kind == "source" and not arg:
            problems.append("`[source]` names no source id")
        elif kind == "source" and arg not in ids:
            problems.append(f"`[source: {arg}]` names no source declared in `sources`")
        elif kind == "observed" and not arg:
            problems.append("`[observed]` needs its evidence: what was run, or which fixture")
        elif kind == "pins":
            pins = [pin.strip() for pin in arg.split(",") if pin.strip()]
            if not pins:
                problems.append("`[pins]` names no test")
            problems += [p for pin in pins if (p := _check_pin(pin, repo_root))]
    return problems


def findings(ref: Reference, pages: frozenset[str], repo_root: Path = Path()) -> list[str]:
    """What is wrong with one page, each line prefixed with its path.

    ``pages`` holds the file names of the bundle's pages, which
    ``superseded_by`` may name. A pin's path is read from ``repo_root``.
    """
    problems = _check_keys(ref.meta)
    problems += _check_trust(ref.meta)
    problems += _check_status(ref, pages)
    problems += _check_sources(ref.meta)
    problems += _check_markers(ref, repo_root)
    return [f"{ref.path}: {problem}" for problem in problems]


def bundle_findings(root: Path) -> list[str]:
    """What is wrong with the bundle itself: its directory, ``index.md`` and ``log.md``."""
    if not root.is_dir():
        return [f"{root}: no such directory"]
    problems = []
    index = root / "index.md"
    if not os.path.lexists(index):
        problems.append(f"{index}: missing; it declares the bundle's `okf_version`")
    else:
        try:
            declared = read_frontmatter(read_text(index)).get("okf_version")
        except ValueError as exc:
            problems.append(f"{index}: {exc}")
        else:
            if declared != OKF_VERSION:
                problems.append(f'{index}: must declare `okf_version: "{OKF_VERSION}"`')
    log = root / "log.md"
    if os.path.lexists(log):
        try:
            text = _normalise(read_text(log))
        except ValueError as exc:
            return [*problems, f"{log}: {exc}"]
        for match in _LOG_HEADING_RE.finditer(text):
            heading = match.group("date").strip()
            if as_day(heading) is None:
                problems.append(f"{log}: heading `## {heading}` is not `## YYYY-MM-DD`")
    return problems


def discover(root: Path) -> list[Path]:
    """The pages: every entry directly in ``root`` whose name ends in ``.md``, in any case.

    ``index.md`` and ``log.md`` are left out. ``Page.MD`` is not skipped:
    :func:`load` refuses it.

    An entry that is no regular file (a directory, a FIFO, a broken link) is
    a page that cannot be read, and so a finding.

    Raises:
        ValueError: when ``root`` cannot be listed.
    """
    if not root.is_dir():
        return []
    try:
        entries = list(root.iterdir())
    except OSError as exc:
        msg = f"cannot be listed: {exc.strerror or exc}"
        raise ValueError(msg) from exc
    return sorted(
        p for p in entries if p.name.lower().endswith(".md") and p.name not in BUNDLE_FILES
    )


def load(path: Path) -> Reference:
    """Read one page.

    Raises:
        ValueError: when its suffix is not the lowercase ``.md``, the file
            cannot be read, or its frontmatter cannot be read as a mapping.
    """
    if not path.name.endswith(".md"):
        msg = "reference pages use the lowercase `.md` suffix"
        raise ValueError(msg)
    meta, body = read_page(read_text(path))
    return Reference(path=path, meta=meta, body=body)


def expiry(ref: Reference, today: dt.date) -> str | None:
    """Why the page is due for re-research, or ``None``.

    A page is stale from the UTC day its ``stale_after`` falls in. A
    deprecated page is never stale.
    """
    stale_after = as_instant(ref.meta.get("stale_after"))
    if ref.status == "deprecated" or stale_after is None:
        return None
    stale_day = stale_after.date()
    return f"stale since {stale_day.isoformat()} (`stale_after`)" if today >= stale_day else None


def summary_line(ref: Reference, today: dt.date) -> str:
    """One line for the page: status, trust tier, dates, and why it is stale."""
    generated = ref.meta.get("generated")
    at = generated.get("at") if isinstance(generated, dict) else None
    line = (
        f"{ref.path}: status={ref.status} trust={ref.trust_tier} "
        f"generated={at!r} stale_after={ref.meta.get('stale_after')!r}"
    )
    reason = expiry(ref, today)
    return f"{line}  <- RE-RESEARCH: {reason}" if reason else line


def main(argv: list[str] | None = None, today: dt.date | None = None) -> int:
    """Check the bundle and its pages; see the module docstring.

    ``today`` defaults to the current UTC date.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "--root", type=Path, default=DEFAULT_ROOT, help=f"the bundle (default: {DEFAULT_ROOT})"
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(),
        help="where the paths of `[pins: ...]` start (default: the current directory)",
    )
    parser.add_argument(
        "--strict", action="store_true", help="also fail on a page whose stale_after has come"
    )
    parser.add_argument("--quiet", action="store_true", help="print findings only, no summary")
    args = parser.parse_args(argv)
    today = today or dt.datetime.now(dt.UTC).date()

    problems = bundle_findings(args.root)
    try:
        paths = discover(args.root)
    except ValueError as exc:
        problems.append(f"{args.root}: {exc}")
        paths = []
    pages = frozenset(path.name for path in paths)
    for path in paths:
        try:
            ref = load(path)
        except ValueError as exc:
            problems.append(f"{path}: {exc}")
            continue
        problems += findings(ref, pages, args.repo_root)
        reason = expiry(ref, today)
        if args.strict and reason:
            problems.append(f"{path}: {reason}")
        if not args.quiet:
            # A file name that is not UTF-8 holds surrogates that stdout cannot encode.
            line = summary_line(ref, today).encode(errors="backslashreplace").decode()
            print(line)  # noqa: T201 - the report is the output
    for problem in problems:
        print(problem, file=sys.stderr)  # noqa: T201 - the report is the output
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
