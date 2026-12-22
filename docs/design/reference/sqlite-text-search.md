---
type: Reference
title: Text search in SQLite that ignores case and accents
description: What LIKE, the NOCASE collation, the ICU extension and FTS5 (the unicode61 and trigram tokenizers, prefix and initial-token queries, prefix indexes, external-content and contentless tables, bm25, highlight and snippet) match when case and accents differ, which of them Python's sqlite3 supports in python:3.15-slim (SQLite 3.46.1) and in uv's managed Python (SQLite 3.55.0), and what an application-side casefold and NFKD column matches instead.
subject_version: "SQLite 3.46.1 (Debian trixie's libsqlite3-0 3.46.1-7+deb13u2, linked by Python 3.15.1's sqlite3 in python:3.15-slim, the current image) and SQLite 3.55.0 (built into uv's managed CPython 3.15.3, run in ghcr.io/astral-sh/uv:0.13.17-trixie-slim, the planned image); sqlite.org documentation of 21 December 2026 (SQLite 3.55.0); SQLite source at tags version-3.44.2, version-3.45.0, version-3.46.1 and version-3.55.0; Python 3.15 documentation (UCD 17.0.0)"
valid_for: "SQLite 3.46 and 3.55; python:3.15-slim on Debian trixie; uv's managed CPython 3.15 while it carries SQLite 3.55"
generated:
  by: process:researching-references
  at: 2026-12-22T08:30:00+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:50:00+01:00
status: stable
sources:
  - id: sqlite-fts5
    title: SQLite, "SQLite FTS5 Extension" (documents SQLite 3.55.0)
    resource: https://www.sqlite.org/fts5.html
    accessed: 2026-12-21
  - id: sqlite-expr
    title: SQLite, "SQL Language Expressions", §5 (LIKE, GLOB, REGEXP, MATCH)
    resource: https://www.sqlite.org/lang_expr.html#like
    accessed: 2026-12-21
  - id: sqlite-datatype
    title: SQLite, "Datatypes In SQLite", §7 Collating Sequences
    resource: https://www.sqlite.org/datatype3.html#collation
    accessed: 2026-12-21
  - id: sqlite-pragma
    title: SQLite, "Pragma statements", PRAGMA case_sensitive_like
    resource: https://www.sqlite.org/pragma.html#pragma_case_sensitive_like
    accessed: 2026-12-21
  - id: sqlite-corefunc
    title: SQLite, "Built-In Scalar SQL Functions", lower() and upper()
    resource: https://www.sqlite.org/lang_corefunc.html#lower
    accessed: 2026-12-21
  - id: sqlite-optoverview
    title: SQLite, "The SQLite Query Optimizer Overview", §5 The LIKE optimization
    resource: https://www.sqlite.org/optoverview.html#the_like_optimization
    accessed: 2026-12-21
  - id: sqlite-changes
    title: SQLite, "Release History Of SQLite"
    resource: https://www.sqlite.org/changes.html
    accessed: 2026-12-21
  - id: sqlite-icu-readme
    title: SQLite source, ext/icu/README.txt at tag version-3.46.1 (GitHub mirror)
    resource: https://raw.githubusercontent.com/sqlite/sqlite/version-3.46.1/ext/icu/README.txt
    accessed: 2026-12-21
  - id: sqlite-tokenize-src
    title: SQLite source, ext/fts5/fts5_tokenize.c at tags version-3.44.2, version-3.45.0, version-3.46.1 and version-3.55.0 (GitHub mirror)
    resource: https://raw.githubusercontent.com/sqlite/sqlite/version-3.46.1/ext/fts5/fts5_tokenize.c
    accessed: 2026-12-22
  - id: sqlite-aux-src
    title: SQLite source, ext/fts5/fts5_aux.c at tags version-3.46.1 and version-3.55.0 (GitHub mirror), fts5Bm25GetData
    resource: https://raw.githubusercontent.com/sqlite/sqlite/version-3.46.1/ext/fts5/fts5_aux.c
    accessed: 2026-12-22
  - id: sqlite-commit-trigram-rd
    title: SQLite check-in e186fe20, "Add the remove_diacritics option to the fts5 trigram tokenizer" (2 November 2023, GitHub mirror)
    resource: https://github.com/sqlite/sqlite/commit/e186fe20f5bddfd9f4d209f354dd6f5efa8e9c85
    accessed: 2026-12-21
  - id: debian-rules
    title: Debian sqlite3 3.46.1-7+deb13u2 (trixie), debian/rules
    resource: https://sources.debian.org/data/main/s/sqlite3/3.46.1-7+deb13u2/debian/rules
    accessed: 2026-12-21
  - id: debian-control
    title: Debian sqlite3 3.46.1-7+deb13u2 (trixie), debian/control
    resource: https://sources.debian.org/data/main/s/sqlite3/3.46.1-7+deb13u2/debian/control
    accessed: 2026-12-21
  - id: py-sqlite3
    title: Python 3.15 documentation, sqlite3 (create_function, create_collation, enable_load_extension)
    resource: https://docs.python.org/3.15/library/sqlite3.html
    accessed: 2026-12-21
  - id: py-str
    title: Python 3.15 documentation, Built-in Types, str.casefold()
    resource: https://docs.python.org/3.15/library/stdtypes.html#str.casefold
    accessed: 2026-12-21
  - id: py-unicodedata
    title: Python 3.15 documentation, unicodedata (normalize, combining; UCD 17.0.0)
    resource: https://docs.python.org/3.15/library/unicodedata.html
    accessed: 2026-12-21
---

# Text search in SQLite that ignores case and accents

The notebook asks for two searches that ignore case and accents: the
`@`-mention popup, which narrows the campaign's entities by title while a
user types and ranks "a title that starts with what was typed first, then a
title with a word that starts with it, then one that contains it" (capture
flow, section 4), and later a full search over titles, summaries and entries'
texts (domain model, section 3). This page records what SQLite's own tools
match when case and accents differ, and what an application-side normalised
column matches instead. Decision 0007 chose SQLite. The current image,
`python:3.15-slim`, links Debian's SQLite 3.46.1; the image is to move to
uv's managed Python, which carries SQLite 3.55.0 (#390). Every observation
below ran on both, and gave the same output unless the claim says how they
differ. The scripts named in the markers are in the working notes on issue
#390, not in this repository. The sqlite.org pages describe 3.55.0.

## Scope

- Covers: everything in the description, plus what FTS5 does with raw user
  input.
- Does not cover: FTS3 and FTS4, custom tokenizers, stemming, speed and index size beyond the documentation's own figures,
  sorting order (collation for ORDER BY), and languages without spaces
  between words.
- Depended on by: no code yet. Informs research issue #390, the capture
  flow's section 4 (mentions) and the domain model's sections 3 and 7.

## Claims

### What Python's sqlite3 has in each image

- The image's Python 3.15.1 `sqlite3` reports SQLite 3.46.1 and is linked
  against `/lib/x86_64-linux-gnu/libsqlite3.so.0` from Debian's
  `libsqlite3-0 3.46.1-7+deb13u2`. [observed: `env.py` and `ldd` on
  `_sqlite3.cpython-315-x86_64-linux-gnu.so` in `python:3.15-slim`]
- Its compile options include `ENABLE_FTS3`, `ENABLE_FTS4`, `ENABLE_FTS5`
  and `ENABLE_LOAD_EXTENSION`, and not `ENABLE_ICU`; FTS3, FTS4, FTS5 and
  the trigram tokenizer (with `remove_diacritics 1`) can be created, and
  `icu_load_collation` does not exist. [observed: `env.py`, `PRAGMA
  compile_options`, Python 3.15.1 with SQLite 3.46.1]
- uv's CPython 3.15.3 reports SQLite 3.55.0, built into its `_sqlite3`
  module (`ldd` shows no `libsqlite3`), so Debian's package does not
  decide the version. Its compile options include `ENABLE_FTS3`, `ENABLE_FTS4`
  and `ENABLE_FTS5`, and neither `ENABLE_ICU` nor Debian's
  `ENABLE_SESSION` and `ENABLE_PREUPDATE_HOOK`; FTS5 and the trigram
  tokenizer with `remove_diacritics 1` can be created, `icu_load_collation`
  does not exist, and `enable_load_extension` exists. [observed: `env.py`
  and `ldd` in `ghcr.io/astral-sh/uv:0.13.17-trixie-slim`, Python 3.15.3]
- Debian builds the library with `--enable-fts5` and without ICU, and builds
  ICU separately as a loadable extension in the package
  `libsqlite3-ext-icu`, which neither image installs. [source:
  debian-rules] [source: debian-control] [observed: `dpkg -l` in
  `python:3.15-slim`]
- `Connection.enable_load_extension` exists only when Python was configured
  with `--enable-loadable-sqlite-extensions`; both images' Pythons have it.
  [source: py-sqlite3] [observed: `env.py`, `hasattr`, Python 3.15.1 and
  3.15.3]
- Python's `create_function(name, narg, func, *, deterministic=False)` and
  `create_collation(name, callable)` register an application function or
  collation on one connection. [source: py-sqlite3]

### LIKE, NOCASE, lower() and upper(): ASCII only

- LIKE ignores case "for ASCII characters by default"; it "is case sensitive
  by default for unicode characters that are beyond the ASCII range", so
  `'a' LIKE 'A'` is true and `'æ' LIKE 'Æ'` is false. [source: sqlite-expr]
  (§5) Observed: `'a' LIKE 'A'` 1, `'æ' LIKE 'Æ'` 0, `'é' LIKE 'É'` 0,
  `'Café' LIKE 'cafe'` 0. [observed: `matching.py`, Python 3.15.1, SQLite
  3.46.1 and 3.55.0]
- NOCASE folds "the 26 upper case characters of ASCII" only; "SQLite does not
  attempt to do full UTF case folding due to the size of the tables
  required". [source: sqlite-datatype] (§7) Observed: `'æ'='Æ' COLLATE
  NOCASE` 0, `'Café Noir'='CAFÉ NOIR' COLLATE NOCASE` 0, `'Café
  Noir'='café noir' COLLATE NOCASE` 1. [observed: `matching.py`, SQLite
  3.46.1 and 3.55.0]
- The built-in `lower()` and `upper()` convert ASCII only; `lower('ÉCOLE')`
  gives `École` and `upper('straße')` gives `STRAßE`. [source:
  sqlite-corefunc] [observed: `matching.py` and `icu.py`, SQLite 3.46.1 and 3.55.0]
- No built-in function or operator removes accents: across 25 queries
  against 19 titles, LIKE never matched `cafe` to `Café`. [observed:
  `matching.py`, SQLite 3.46.1 and 3.55.0, identical output]
- A LIKE pattern can use an index only when the column's index uses NOCASE
  and `case_sensitive_like` is off (or BINARY and on), the pattern does not
  begin with a wildcard, and the right-hand side is a literal or a bound
  string; `x%` then becomes a range. [source: sqlite-optoverview] (§5)
  Observed: `LIKE 'mi%'` on a NOCASE-indexed column is
  `SEARCH ... (t>? AND t<?)`, on a BINARY-indexed column and with
  `'%mi%'` it is a scan. [observed: `ranking.py`, `EXPLAIN QUERY PLAN`,
  SQLite 3.46.1 and 3.55.0]
- `PRAGMA case_sensitive_like` has been deprecated since 3.44.0, "as its use
  when the schema contains LIKE operators can lead to reports of database
  corruption". [source: sqlite-changes] (3.44.0) [source: sqlite-pragma]

### The ICU extension

- The ICU extension gives `upper()`, `lower()` and LIKE case mapping "for
  the full range of unicode characters" (LIKE through `u_foldCase()`), adds
  `icu_load_collation(locale, name)` and a REGEXP operator. [source:
  sqlite-icu-readme] (§1)
- With the ICU extension loaded, "the case_sensitive_like pragma" either has
  no effect or replaces ICU's LIKE, and "the ICU extension LIKE operator is
  always case insensitive". [source: sqlite-icu-readme] (§3.1)
- Loaded from Debian's `libsqlite3-ext-icu 3.46.1-7+deb13u2` (with
  `libicu76 76.1-4`) into either image's Python, SQLite 3.46.1 or 3.55.0: `'é' LIKE 'É'` and `'æ' LIKE
  'Æ'` become 1; `'cafe' LIKE 'café'`, `'straße' LIKE 'STRASSE'` and
  `'istanbul' LIKE 'İSTANBUL'` stay 0; `lower('ÉCOLE İ')` gives `école i̇`
  (with U+0307) and `upper('straße')` `STRASSE`. ICU's LIKE folds case and
  does not remove accents. The extension, built for 3.46.1, loads into
  3.55.0. [observed: `icu.py` in throwaway `python:3.15-slim` and uv
  containers with `apt-get install libsqlite3-ext-icu`, SQLite 3.46.1 and
  3.55.0, identical output]
- A collation from `icu_load_collation('und-u-ks-level1', 'base')` (primary
  strength) compares `'Café' = 'cafe'`, `'Straße' = 'strasse'` and
  `'Ærendil' = 'aerendil'` as equal; a collation decides equality and order,
  and LIKE does not use it (`'Café Noir' LIKE 'cafe%'` stays 0). [observed:
  `icu.py`, as above]

### FTS5: the unicode61 tokenizer

- unicode61 is the default tokenizer; letters, numbers and private-use
  characters (`L* N* Co`) are token characters and everything else
  separates tokens, by the Unicode 6.1 categories; it "is case-insensitive
  according to the rules defined by Unicode 6.1". [source: sqlite-fts5]
  (§4.3.1)
- `remove_diacritics` is 0, 1 or 2, default 1; 1 and 2 remove diacritics
  "from Latin script characters", but 1 does not when one codepoint carries
  more than one diacritic, such as U+1ED9 (ộ), "technically a bug" kept for
  compatibility; 2 removes them "from all Latin characters". [source:
  sqlite-fts5] (§4.3.1) Option 2 was added in 3.27.0. [source:
  sqlite-changes] (3.27.0)
- Observed terms with `remove_diacritics 0 / 1 / 2`: `Café` gives
  `café / cafe / cafe`; `Hội` gives `hội / hội / hoi`; `İstanbul` gives
  `İstanbul / istanbul / istanbul` (with 0, İ is not folded at all);
  `Łódź` gives `łódź / łodz / łodz`; `Straße` gives `straße` with all
  three; `Ærendil` `ærendil`, `Øresund` `øresund`, the ligatures `ĳzer`
  (U+0133) and `ﬁnal` (U+FB01) and the digraph `ǅemal` (folded to `ǆemal`)
  are kept as single letters. So unicode61 maps no letter to two (ß to ss, æ
  to ae, ĳ to ij), and does not strip ø or ł, which have no decomposition.
  [observed: `vocab.py`, `fts5vocab` instance table, SQLite 3.46.1 and
  3.55.0, identical output]
- Text stored decomposed (`Cafe` + U+0301) and typed composed (`café`)
  match with `remove_diacritics` 1 or 2, because combining marks are folded
  away; with 0 they do not, and neither does LIKE. [observed:
  `matching.py` and `vocab.py`, SQLite 3.46.1 and 3.55.0]
- Punctuation splits words: `O'Neil` gives `o`, `neil`; `half-elf` gives
  `half`, `elf`; `tokenchars` and `separators` change that set. [observed:
  `vocab.py`] [source: sqlite-fts5] (§4.3.1)

### FTS5: prefix and initial-token queries

- A `*` after a string marks its last token as a prefix token, matching
  "any document token of which it is a prefix"; a `*` inside the quotes is
  passed to the tokenizer instead. [source: sqlite-fts5] (§3.3)
- A `^` before a phrase matches only "if it starts at the first token in a
  column"; it cannot sit inside a phrase or a NEAR group. [source:
  sqlite-fts5] (§3.4) It was added in 3.22.0. [source: sqlite-changes]
  (3.22.0)
- Against the titles Millstone, Old Mill, The Windmill, Mill, Miller's Rest,
  Camille, Mila the Bold and Old Millstone Road, with unicode61
  `remove_diacritics 2`: `^ "mill"*` matched Millstone, Mill and Miller's
  Rest; `"mill"*` added Old Mill and Old Millstone Road; neither matched The
  Windmill or Camille. `"m"*` and `"mi"*` work from one character;
  `^ "old mi"*` matches the two titles starting "Old Mi"; `"dun"*` finds
  Dún Ailinne and `"cafe n"*` Café Noir. [observed: `ranking.py`, SQLite
  3.46.1 and 3.55.0, identical output]
- A prefix query is a range scan over the terms; the `prefix` option
  (`prefix='2 3'`) adds a separate index per prefix length in characters
  to speed up such queries. [source: sqlite-fts5] (§4.2)

### FTS5: the trigram tokenizer

- The trigram tokenizer (added in 3.34.0) indexes every run of three
  characters, so a query token "may match any sequence of characters within
  a row, not just a complete token". [source: sqlite-fts5] (§4.3.4) [source:
  sqlite-changes] (3.34.0)
- `case_sensitive` is 0 (default) or 1; `remove_diacritics` is 0 (default)
  or 1 and may be 1 only with `case_sensitive 0`. [source: sqlite-fts5]
  (§4.3.4) Setting both to 1 fails with "error in tokenizer constructor".
  [observed: `sync.py`, SQLite 3.46.1 and 3.55.0]
- `remove_diacritics` for trigram is absent from `fts5_tokenize.c` at
  3.44.2 and present at 3.45.0; the check-in that added it is dated
  2 November 2023, after 3.44.0 (1 November 2023); the release history does
  not mention it. So it first shipped in 3.45.0. [source:
  sqlite-tokenize-src] [source: sqlite-commit-trigram-rd] [source:
  sqlite-changes]
- In the trigram tokenizer any non-zero `remove_diacritics` value uses the
  same folding as unicode61's `remove_diacritics 2`, and the parser accepts
  2 as well. [source: sqlite-tokenize-src] (`fts5TriCreate`, 3.46.1 and
  3.55.0)
  Observed: `hoi` finds `Hội An` with trigram `remove_diacritics 1`.
  [observed: `matching.py`, SQLite 3.46.1 and 3.55.0]
- Case folding in trigram is Unicode-wide even without
  `remove_diacritics`: `CAFÉ` matches `Café` with `tri MATCH`. [observed:
  `matching.py`, SQLite 3.46.1 and 3.55.0] Folding is per character, as in unicode61:
  ß, æ, ø, ł and the ligatures stay. [observed: `vocab.py`]
- "Substrings consisting of fewer than 3 unicode characters do not match any
  rows when used with a full-text query." [source: sqlite-fts5] (§4.3.4)
  Observed: `mi` and `m` return nothing from a trigram MATCH while
  `mill` returns all seven titles containing it, The Windmill and Camille
  included. [observed: `ranking.py`, SQLite 3.46.1 and 3.55.0]
- Unless `remove_diacritics` is set, a trigram table also serves LIKE and
  GLOB from its index (with `case_sensitive 1`, GLOB only), not when LIKE has
  an ESCAPE clause; a LIKE or GLOB pattern without three non-wildcard
  characters in a row falls back to "a linear scan of the entire table".
  [source: sqlite-fts5] (§4.3.4) The query plan shows `INDEX 0:L0` for LIKE
  on a plain trigram table and `INDEX 0:` on one with `remove_diacritics
  1`; for `'%mi%'` it still shows `0:L0`, so the plan does not reveal the
  fallback. [observed: `ranking.py`, `EXPLAIN QUERY PLAN`, SQLite 3.46.1 and 3.55.0]
- LIKE on a trigram table keeps LIKE's ASCII-only case rule and matches no
  accents: `title LIKE '%CAFÉ%'` finds nothing where `MATCH '"CAFÉ"'`
  finds Café Noir, and `LIKE '%dun%'` misses Dún Ailinne. [observed:
  `matching.py` and `ranking.py`, SQLite 3.46.1 and 3.55.0]
- With `detail=none` or `detail=column`, a trigram full-text query may
  not contain a token longer than three characters. [source: sqlite-fts5]
  (§4.3.4) Observed: `MATCH 'mill'` fails with "phrase queries are not
  supported (detail!=full)", `'mil'` and LIKE work. [observed: `sync.py`,
  SQLite 3.46.1 and 3.55.0]

### FTS5: raw user input

- FTS5's query syntax gives meaning to `"`, `*`, `^`, `:`, `+`, `(`, `)`,
  `-`, `{` `}` and the case-sensitive barewords AND, OR, NOT and NEAR;
  an unquoted bareword holds only ASCII letters, digits, the underscore,
  U+001A and non-ASCII characters, and a string with any other character
  must be quoted. A string in double
  quotes, with an inner `"` doubled, is passed to the tokenizer as one
  phrase. [source: sqlite-fts5] (§3, §3.1)
- Typed as raw MATCH strings, `O'Neil`, `AND`, `mill OR`, `say "hi`,
  `NEAR(`, `*`, `-` and the empty string raise errors; `half-elf` raises
  "no such column: elf"; `title:mill` is read as a column filter. The same
  inputs wrapped as `"…"*`, inner quotes doubled, raised no error.
  [observed: `ranking.py`, SQLite 3.46.1 and 3.55.0]

### FTS5: content tables and keeping them in step

- By default an FTS5 table stores its own copy of each row. `content=''`
  makes a contentless table, which stores only the index and returns NULL for
  every column but the rowid; `content='name'` makes an external-content
  table, which reads column values from a table, virtual table or view by
  rowid, and "it is the responsibility of the user to ensure that the
  contents of the full-text index are consistent". [source: sqlite-fts5]
  (§4.4)
- The documented way to keep an external-content table in step is three
  triggers on the content table: after insert, insert the new row; after
  delete, the `'delete'` command with the old values; after update, both.
  [source: sqlite-fts5] (§4.4.3) The `'delete'` command needs the values
  that were indexed; other values leave the index "in an unpredictable
  state". [source: sqlite-fts5] (§6.3)
- Creating the triggers does not index rows already there; `'rebuild'`
  discards the index and rebuilds it from the content table, and is not
  available for contentless tables. [source: sqlite-fts5] (§4.4.4, §6.12)
- With the three triggers, an update replaced the old title's terms, a
  rolled-back insert left nothing in the index, and a column filter
  (`summary : cafe`) worked. With the update trigger dropped, the old title
  still matched and returned the new title's row, and the new title did not
  match until `'rebuild'`. [observed: `sync.py`, SQLite 3.46.1 and 3.55.0]
- `integrity-check` compares an external-content index with its content
  table only when `rank` is 1. [source: sqlite-fts5] (§6.7) Observed: on the
  out-of-step index, the plain and `rank=0` forms passed and `rank=1` failed
  with `SQLITE_CORRUPT_VTAB`, worded "database disk image is malformed" in
  3.46.1 and "fts5: checksum mismatch for table ..." in 3.55.0. [observed:
  `integrity.py` and `sync.py`, SQLite 3.46.1 and 3.55.0]
- An external-content table over a view joining two tables matched, read
  both columns and highlighted through the view, and `'rebuild'` filled it.
  [observed: `sync.py`, SQLite 3.46.1 and 3.55.0] Triggers on the base
  tables are then the application's to write; the documentation's trigger
  example uses a table. [source: sqlite-fts5] (§4.4.3)
- Contentless-delete tables (`content='', contentless_delete=1`, since
  3.43.0) accept DELETE, INSERT OR REPLACE and an UPDATE that sets every
  column; a plain contentless table refuses DELETE ("cannot DELETE from
  contentless fts5 table"). [source: sqlite-fts5] (§4.4.1, §4.4.2)
  [observed: `sync.py`, SQLite 3.46.1 and 3.55.0] Reading a column or `highlight()` on
  a contentless-delete table returns NULL. [observed: `sync.py`]
- `contentless_unindexed=1` and `locale=1` (3.47.0) and
  `fts5_insttoken()` (3.48.0) do not exist in 3.46.1 ("unrecognized
  option", "no such function"); they work in 3.55.0, where a contentless
  table with `contentless_unindexed=1` returned its UNINDEXED column's value
  and NULL for the indexed one. `tokendata=1` (3.45.0) and the
  `secure-delete` option (3.42.0) exist in both. [source:
  sqlite-changes] [observed: `sync.py` and `versions.py`, SQLite 3.46.1 and
  3.55.0]
- By default deleted or updated rows leave old full-text entries in the file
  until merges remove them, from which "anyone with access to the database
  can ... trivially reconstruct the contents of deleted FTS5 table rows";
  `secure-delete` removes them, together with `PRAGMA secure_delete` for the
  file itself. [source: sqlite-fts5] (§6.13) Setting `secure-delete` on a
  contentless-delete table is accepted with no effect in 3.46.1 and is an
  error in 3.55.0 ("'secure-delete' may not be used with a
  contentless_delete=1 table"). [source: sqlite-changes] (3.55.0) [observed:
  `versions.py`, SQLite 3.46.1 and 3.55.0]
- The FTS5 index is written in the same database transaction as the write
  whose trigger feeds it: the rolled-back insert above left no terms. No
  page read states this; it is an inference from that observation.
  [observed: `sync.py`]
- A trigger that calls an application function registered with
  `create_function` fails with "no such function" on any connection that
  did not register it. [observed: `sync.py`, two connections to one file,
  SQLite 3.46.1 and 3.55.0]

### FTS5: ranking, highlight and snippet

- `bm25()` returns a better match as a numerically lower value; optional
  arguments weight each column; the hidden `rank` column holds `bm25()` by
  default and is faster to sort by. [source: sqlite-fts5] (§5.1.1, §5.2)
  `rank MATCH 'bm25(10.0, 5.0)'` or the `'rank'` option changes its
  mapping. [source: sqlite-fts5] (§5.2, §6.11)
- bm25's inverse document frequency is clamped to 1e-6 when a phrase occurs
  in at least half the rows. [source: sqlite-aux-src] (3.46.1 and 3.55.0)
  Observed: `mill` in seven of ten trigram-indexed titles scored the same
  for every row (printed `-0.0` by 3.46.1 and `0.0` by 3.55.0),
  so bm25 did not order them. bm25 knows nothing of where in a title a match
  falls. [observed: `ranking.py`, SQLite 3.46.1 and 3.55.0]
- The three tiers "starts with", "a word starts with", "contains" can be
  computed in one statement as a UNION of `^ "q"*` and `"q"*` on a
  unicode61 table and `"q"` on a trigram table, each tagged with its tier,
  keeping each row's lowest tier; for `mill` that gave Mill, Miller's Rest,
  Millstone (1), Old Mill, Old Millstone Road (2), Camille, The Windmill (3).
  [observed: `ranking.py`, SQLite 3.46.1 and 3.55.0]
- `highlight(table, column, open, close)` returns the stored text, accents
  and case intact, with each match marked: `[Café] Noir` for `"cafe"*`,
  `The Wind[mill]` for trigram `"mill"`. `snippet()` picks a fragment of at
  most 64 tokens with the most matches: `…At the old [mill] the [miller], a
  nervous…`. [source: sqlite-fts5] (§5.1.2, §5.1.3) [observed:
  `ranking.py`, SQLite 3.46.1 and 3.55.0]

### An application-side normalised column, for contrast

- `str.casefold()` removes "all case distinctions", for example ß becomes
  "ss", following the Unicode Standard's default case folding (§3.13.3).
  [source: py-str] NFKD applies compatibility decomposition, and
  `unicodedata.combining()` identifies the combining marks left after it;
  Python 3.15's `unicodedata` uses UCD 17.0.0. [source: py-unicodedata]
- A column holding `casefold`, then NFKD, then the combining marks dropped,
  queried with the typed text normalised the same way, matched `strasse` to
  Straße, `ijzer` to `ĳzerwinkel`, `final` to `ﬁnal` and `dzemal` to
  `ǅemal`, which no SQLite mechanism did, and `hoi` to Hội and `istanbul`
  to İstanbul, as unicode61 `remove_diacritics 2` and trigram
  `remove_diacritics 1` also did; it still kept æ, ø and ł (`ærendil`, `øresund`, `łodz`),
  and dotless ı stays apart from i. [observed: `matching.py`, Python 3.15.1
  with SQLite 3.46.1 and Python 3.15.3 with SQLite 3.55.0, same rows]

## Where this project departs from the subject

Nothing is built yet.

## Not covered

- Speed and index size at the notebook's volume: no measurement was run;
  the documentation's one figure (an index of 743 MiB with `detail=full` for
  1,636 MiB of email) is not the notebook's shape.
- Characters assigned after Unicode 6.1: unicode61 classifies by 6.1, so a
  later letter may count as a separator. Not observed; a probe with a letter
  added in a later Unicode version would settle it.
- Dutch "ĳ" treated as "y", and other language-specific equivalences
  (German ä as ae): none of the mechanisms above does either; a locale-aware
  custom tokenizer (`locale=1`, 3.47.0 and later) is the documented hook and
  was not tried.
- FTS5's behaviour under the online backup API and `VACUUM`: the index is
  ordinary tables in the file, but no observation was run.
