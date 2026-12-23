---
type: Reference
title: "How strictly SQLite types values, and how it stores identifiers and moments, with Python's sqlite3 and uuid"
description: SQLite's type affinity, STRICT tables, the rowid alias, 16-byte identifiers as BLOB or TEXT, moments and the date and time functions, Python's sqlite3 adapters and converters, and Python's uuid7 against RFC 9562.
subject_version: "Observed on SQLite 3.46.1 (Debian's, in python:3.15-slim, Python 3.15.1; the current image), 3.55.0 (uv's Python 3.15.3 in ghcr.io/astral-sh/uv:0.13.17-trixie-slim; the planned image) and 3.53.1 (host, Python 3.15.2); sqlite.org docs as of 3.55.0; Python 3.15 docs; RFC 9562"
valid_for: "SQLite 3.46.1 to 3.55.x; Python 3.15 (python:3.15-slim, and uv-managed 3.15.3 on ghcr.io/astral-sh/uv 0.13.x); RFC 9562"
generated:
  by: process:researching-references
  at: 2026-12-22T08:28:00+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:29:16+01:00
status: stable
sources:
  - id: sqlite-datatype3
    title: SQLite, "Datatypes In SQLite"
    resource: https://www.sqlite.org/datatype3.html
    accessed: 2026-12-21
  - id: sqlite-strict
    title: SQLite, "STRICT Tables"
    resource: https://www.sqlite.org/stricttables.html
    accessed: 2026-12-21
  - id: sqlite-createtable
    title: SQLite, "CREATE TABLE" (§3.2 DEFAULT, §3.7 CHECK, §5 ROWIDs and the INTEGER PRIMARY KEY)
    resource: https://www.sqlite.org/lang_createtable.html
    accessed: 2026-12-21
  - id: sqlite-rowidtable
    title: SQLite, "Rowid Tables"
    resource: https://www.sqlite.org/rowidtable.html
    accessed: 2026-12-21
  - id: sqlite-withoutrowid
    title: SQLite, "Clustered Indexes and the WITHOUT ROWID Optimization"
    resource: https://www.sqlite.org/withoutrowid.html
    accessed: 2026-12-21
  - id: sqlite-quirks
    title: SQLite, "Quirks, Caveats, and Gotchas In SQLite" (§3.1, §3.2)
    resource: https://www.sqlite.org/quirks.html
    accessed: 2026-12-21
  - id: sqlite-datefunc
    title: SQLite, "Date And Time Functions"
    resource: https://www.sqlite.org/lang_datefunc.html
    accessed: 2026-12-21
  - id: sqlite-releases
    title: SQLite, "Release History" (3.31.0, 3.37.0, 3.38.0, 3.40.0, 3.42.0, 3.43.0, 3.46.0, 3.51.0, 3.53.0, 3.54.0)
    resource: https://www.sqlite.org/changes.html
    accessed: 2026-12-21
  - id: sqlite-rescode
    title: SQLite, "Result and Error Codes" (SQLITE_CONSTRAINT_DATATYPE)
    resource: https://www.sqlite.org/rescode.html
    accessed: 2026-12-21
  - id: py-sqlite3
    title: Python 3.15 documentation, sqlite3 (SQLite and Python types; default adapters and converters; adapter and converter recipes; PARSE_DECLTYPES, PARSE_COLNAMES)
    resource: https://docs.python.org/3.15/library/sqlite3.html
    accessed: 2026-12-21
  - id: py-uuid
    title: Python 3.15 documentation, uuid
    resource: https://docs.python.org/3.15/library/uuid.html
    accessed: 2026-12-21
  - id: py-whatsnew-312
    title: Python documentation, "What's New In Python 3.12" (Deprecated, sqlite3)
    resource: https://docs.python.org/3.15/whatsnew/3.12.html
    accessed: 2026-12-21
  - id: py-whatsnew-314
    title: Python documentation, "What's New In Python 3.14" (uuid)
    resource: https://docs.python.org/3.15/whatsnew/3.14.html
    accessed: 2026-12-21
  - id: py-whatsnew-315
    title: Python documentation, "What's New In Python 3.15" (sqlite3)
    resource: https://docs.python.org/3.15/whatsnew/3.15.html
    accessed: 2026-12-21
  - id: rfc9562
    title: RFC 9562, "Universally Unique IDentifiers (UUIDs)" (§2.1, §5.7, §6.1, §6.2, §6.9, §6.11, §6.12, §6.13, §8)
    resource: https://www.rfc-editor.org/rfc/rfc9562.txt
    accessed: 2026-12-21
---

# How strictly SQLite types values, and how it stores identifiers and moments

What SQLite does with a value's type, what a STRICT table refuses, what the
rowid is, how a 16-byte identifier behaves as BLOB or TEXT, how SQLite
represents a moment, and what Python's `sqlite3` and `uuid` add. The
current image, `python:3.15-slim`, links SQLite 3.46.1; the image is to move
to uv's managed Python 3.15.3, which carries 3.55.0, the release sqlite.org
documents. Features carry the release that brought them, and observations
ran on both, with the host's 3.53.1 for contrast; where they differ, the
claim says how.
Decision 0007 asked for this page before the first feature that stores data.

## Scope

- Covers: storage classes and type affinity; STRICT tables; the rowid and
  INTEGER PRIMARY KEY; WITHOUT ROWID as it bears on a BLOB key; BLOB against
  TEXT for a 16-byte identifier; the date and time functions, the three
  representations of a moment, `subsec` and time zones; Python's
  `sqlite3` adapters, converters and `detect_types`; Python's `uuid6`,
  `uuid7`, `uuid8`; RFC 9562 on UUIDv7 as a database key and on the time
  it reveals.
- Does not cover: the shape of identifiers in the API (research issue
  #391); foreign keys and other constraints, text search, migrations,
  backups and how Python's `sqlite3` opens database transactions, which
  have pages of their own; performance beyond the one size measurement
  below.
- Depended on by: `src/whatshisname/storage/values.py`, `tables.py` beside it,
  and [`docs/design/storage.md`](../storage.md). Informed research issue #390.

## Claims

### Storage classes and affinity

- Every value has one of five storage classes, NULL, INTEGER, REAL, TEXT
  and BLOB; "the datatype of a value is associated with the value itself,
  not with its container", and any column except an INTEGER PRIMARY KEY
  "may be used to store a value of any storage class". [source:
  sqlite-datatype3] (§1, §2)
- There is no BOOLEAN storage class: TRUE and FALSE are the integers 1 and
  0 (keywords since 3.23.0). There is no DATETIME storage class either.
  [source: sqlite-datatype3] (§2.1, §2.2) [source: sqlite-quirks] (§3.1,
  §3.2)
- Outside a STRICT table, a column's affinity comes from its declared type
  by five rules in order: contains "INT" gives INTEGER; "CHAR", "CLOB" or
  "TEXT" gives TEXT; "BLOB" or no type gives BLOB; "REAL", "FLOA" or "DOUB"
  gives REAL; anything else gives NUMERIC. So `DATETIME`, `BOOLEAN` and
  `DECIMAL` get NUMERIC, `STRING` gets NUMERIC and `FLOATING POINT` gets
  INTEGER, and the length in `VARCHAR(255)` is ignored. [source:
  sqlite-datatype3] (§3.1, §3.1.1)
- A TEXT-affinity column turns numbers into text. A NUMERIC or INTEGER
  column turns a well-formed integer or real literal into INTEGER or REAL,
  stores a real with no fraction as an integer, and keeps anything else,
  hexadecimal literals included, as TEXT. A REAL column forces integers to
  floating point. A BLOB-affinity column converts nothing. NULL and BLOB
  values are never converted. [source: sqlite-datatype3] (§3)
- Observed in an ordinary table: `'0123'`, `'1e3'` and `'3.0'` became the
  integers 123, 1000 and 3 under `INTEGER`, `NUMERIC`, `DATETIME`,
  `BOOLEAN`, `UUID` and `STRING`, and stayed text under `TEXT` and
  `VARCHAR(3)`, which kept `'abcdefgh'` whole; `'true'`, `'0x1F'` and
  `'2026-12-21 10:00:00'` stayed TEXT and `x'0102'` BLOB everywhere. [observed: `affinity.py`, run in
  `python:3.15-slim` (Python 3.15.1, SQLite 3.46.1) and on the host (Python
  3.15.2, SQLite 3.53.1), 21 December 2026, and in
  `ghcr.io/astral-sh/uv:0.13.17-trixie-slim` (uv's Python 3.15.3, SQLite
  3.55.0), 22 December 2026; "SQLite 3.46.1, 3.53.1 and 3.55.0" below means
  these three runs]
- Comparison orders storage classes: NULL, then INTEGER and REAL compared
  numerically, then TEXT by collating sequence, then BLOB by `memcmp()`.
  Before comparing, affinity may convert between INTEGER, REAL and TEXT.
  ORDER BY sorts the same way with no conversion. [source: sqlite-datatype3] (§4.1, §4.2, §6)
- `PRAGMA integrity_check` has, since 3.40.0, reported a TEXT-affinity
  column of a non-STRICT table holding a number and a NUMERIC column holding text that could be
  converted. [source: sqlite-releases] (3.40.0, item 7)

### STRICT tables

- STRICT is a per-table option since 3.37.0, written after the closing
  parenthesis of CREATE TABLE. A STRICT table must give every column a
  type, and the type must be one of INT, INTEGER, REAL, TEXT, BLOB or ANY;
  "No other datatype names are allowed". [source: sqlite-strict] (§1, §2)
- A value for a non-ANY column is coerced "using the usual affinity rules";
  if it "cannot be losslessly converted", SQLITE_CONSTRAINT_DATATYPE is
  raised. A column of type ANY accepts and preserves any value with no
  coercion, so `'000123'` stays TEXT, where an ordinary table's ANY column
  would make it 123. [source: sqlite-strict] (§2, §3)
- SQLITE_CONSTRAINT_DATATYPE is the extended code 3091 for "an insert or
  update attempted to store a value inconsistent with the column's declared
  type in a table defined as STRICT". [source: sqlite-rescode]
- In a STRICT table, PRIMARY KEY columns are implicitly NOT NULL, though
  NULL into an INTEGER PRIMARY KEY still gets a new rowid. CHECK, FOREIGN
  KEY, UNIQUE, DEFAULT, COLLATE, generated columns and AUTOINCREMENT "work
  the same", and so does the file format. [source: sqlite-strict] (§2)
- A database with a STRICT table opens only in 3.37.0 or later, unless an
  older library sets `PRAGMA writable_schema=ON` and enforces nothing.
  [source: sqlite-strict] (§4, §4.1)
- The refusals, the same on all three releases: a column with no type fails
  with "missing datatype for s1.a"; `UUID`, `DATETIME`, `timestamp`,
  `VARCHAR(10)` and `BOOLEAN` fail with "unknown datatype for s2.a:
  "UUID"" and the like (`OperationalError`). `'abc'` into INTEGER fails
  with "cannot store TEXT value in INTEGER column s7.a" (`IntegrityError`);
  the message names REAL for `3.5` and for `'9223372036854775808'`, BLOB
  for bytes, and INT for an integer into a BLOB column. [observed: `strict.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- What STRICT coerces, the same on all three: `'123'` and `' 123'` into INTEGER
  become 123, `3.0` into INTEGER becomes 3, `7` into REAL becomes 7.0,
  `'1.5'` into REAL becomes 1.5, and `7` and `1.5` into TEXT become
  `'7'` and `'1.5'`. A BLOB column accepts only a BLOB, and a TEXT column
  refuses a BLOB. [observed: `strict.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Python's exception for a STRICT refusal carries `sqlite_errorcode` 3091
  and `sqlite_errorname` `'unknown'`, and the `sqlite3` module has no
  `SQLITE_CONSTRAINT_DATATYPE` constant, while a CHECK failure is named
  `SQLITE_CONSTRAINT_CHECK` (275) and a NULL key `SQLITE_CONSTRAINT_NOTNULL`.
  Same on Python 3.15.1, 3.15.2 and 3.15.3. [observed: `errname.py` and
  `strict.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A CHECK constraint is evaluated on insert and update, cast to NUMERIC,
  and fails only when the result is zero; NULL passes. CHECK is not
  verified on reads, and `PRAGMA ignore_check_constraints=ON` turns it off.
  [source: sqlite-createtable] (§3.7)
- A CHECK sees the value after coercion: `x INTEGER CHECK (typeof(x) =
  'integer')` accepted `'123'`, ordinary or STRICT. With STRICT `id BLOB
  CHECK (length(id) = 16)`, a TEXT value failed the datatype test first
  and a 15-byte BLOB failed the CHECK. `CHECK (at =
  strftime('%Y-%m-%dT%H:%M:%fZ', at))` accepted `'2026-12-21T09:00:00.000Z'`
  and refused `'2026-12-21 09:00:00'` and a `+01:00` offset. [observed: `check_coerce.py` and
  `strict.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- That CHECK with `=` accepted `'junk'`, because `strftime` answers NULL to it
  and NULL passes. With `at IS strftime('%Y-%m-%dT%H:%M:%fZ', at)` it was
  refused, and so were the empty text, `'12:00'`, `'2026-02-30T00:00:00.000Z'`
  and a moment without its milliseconds; all 1,000 milliseconds of a second
  passed. `'now'` failed with "non-deterministic use of strftime() in a CHECK
  constraint" (`OperationalError`). [observed:
  `moment_check.py`, for #446, SQLite 3.55.0] [pins:
  tests/storage/test_values.py::test_sqlite_refuses_a_moment_in_another_form,
  tests/storage/test_values.py::test_every_millisecond_passes_the_check]
- Release 3.51.0 notes "Enforce STRICT typing on computed columns".
  [source: sqlite-releases] (3.51.0, item 14) On 3.46.1 a STRICT table
  stored `'xyz'` in an `INTEGER GENERATED ALWAYS AS (a)` column, stored or
  virtual, without error, and only `PRAGMA integrity_check` reported
  "non-INTEGER value in g.b"; on 3.53.1 and 3.55.0 the same insert failed
  with "cannot store TEXT value in INTEGER column g.c". [observed: `strict.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### The rowid and INTEGER PRIMARY KEY

- Every table not declared WITHOUT ROWID has a 64-bit signed integer key,
  the rowid, readable as `rowid`, `oid` or `_rowid_` unless a declared
  column takes the name. A single-column primary key declared exactly
  `INTEGER` becomes an alias for the rowid; `INT`, `BIGINT` and others
  make an ordinary column with a unique index, and `INTEGER PRIMARY KEY DESC`
  is not an alias either, a kept bug. [source: sqlite-createtable] (§5)
- An INTEGER PRIMARY KEY holds only integers; storing NULL, a BLOB, or text
  or a real that does not convert losslessly fails with "datatype
  mismatch", and inserting NULL picks a new rowid. [source:
  sqlite-createtable] (§5) Observed: `'12'` was stored as 12, and `'abc'`
  and `1.5` failed with `IntegrityError` named `SQLITE_MISMATCH`; in a
  table with `INT PRIMARY KEY`, NULL and `'abc'` were accepted.
  [observed: `rowid.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- "If the rowid is not aliased by INTEGER PRIMARY KEY then it is not
  persistent and might change. In particular the VACUUM command will change
  rowids". [source: sqlite-rowidtable] Observed: after deleting the
  even-numbered rows and VACUUM, a table without an alias had its rowids 1,
  3, 5, 7, 9 renumbered 1 to 5; the aliased table kept 1, 3, 5, 7, 9.
  [observed: `rowid.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Without AUTOINCREMENT the next rowid was one more than the largest left:
  with rows 1, 3, 5, 7, 9, deleting 9 and inserting gave 8, a number an
  earlier deleted row had held. [observed: `rowid.py`, SQLite 3.46.1 and
  3.53.1]
  The AUTOINCREMENT rules are in
  [database-commit-order.md](database-commit-order.md).
- In an ordinary rowid table a PRIMARY KEY that is not the rowid alias "is
  really the same thing as a UNIQUE constraint" and its columns may hold
  NULL. [source: sqlite-rowidtable] Observed: two rows with a NULL `TEXT
  PRIMARY KEY` were both accepted. [observed: `affinity.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A WITHOUT ROWID table must have a PRIMARY KEY, enforces NOT NULL on it,
  cannot use AUTOINCREMENT, and is "likely to be helpful for tables that
  have non-integer or composite (multi-column) PRIMARY KEYs and that do not
  store large strings or BLOBs"; it works best when a row is under about a
  twentieth of a page. [source: sqlite-withoutrowid] (§2, §4)

### A 16-byte identifier as BLOB or TEXT

- RFC 9562: "where feasible, UUIDs SHOULD be stored within database
  applications as the underlying 128-bit binary value", since text takes
  288 bits; binary "requires less space and may result in faster data
  access", text "may require less translation". [source: rfc9562] (§6.13)
- BLOBs compare with `memcmp()` and no collating sequence applies to them.
  [source: sqlite-datatype3] (§4.1, §7)
- The page says that applying TEXT affinity converts a BLOB "by simply
  interpreting the binary BLOB content as a text string" [source:
  sqlite-datatype3] (§4.2), yet no comparison observed made a BLOB equal a
  TEXT: a TEXT column holding `'ab'` against `x'6162'`, a BLOB column
  holding `x'6162'` against `'ab'`, either way round, and a BLOB key
  against its hyphenated string, its hex string or `CAST(x'0102' AS TEXT)`
  all gave false. A TEXT key was not found by the same string in upper
  case. [observed: `blob_text.py`, `uuid_blob.py` and `affinity.py`,
  SQLite 3.46.1, 3.53.1 and 3.55.0]
- Python's `sqlite3` binds `bytes` as BLOB and returns BLOB as `bytes`
  [source: py-sqlite3] (SQLite and Python types); binding a `uuid.UUID`
  directly fails with "Error binding parameter 1: type 'UUID' is not
  supported" (`ProgrammingError`). [observed: `uuid_blob.py`, Python 3.15.1, 3.15.2 and 3.15.3]
- `UUID.bytes` is the 16 bytes in big-endian order, and UUID objects
  compare by their `int`. [source: py-uuid] So `memcmp()` order of
  `UUID.bytes` is the order of the UUIDs' integers.
- Observed: 5,000 UUIDv7 values inserted in random order into STRICT
  WITHOUT ROWID tables came back in generation order under `ORDER BY id`,
  both as 16-byte BLOBs and as their lower-case hyphenated strings;
  `length(id)` was 16 and 36; a lookup by BLOB key used `SEARCH kb USING
  PRIMARY KEY (id=?)`. [observed: `uuid_blob.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Observed: 100,000 rows of a STRICT rowid table keyed by a UUIDv7 primary
  key plus one integer, after VACUUM, took 5,267,456 bytes with BLOB keys
  and 9,334,784 with TEXT keys, one run each. [observed: `uuid_blob.py`
  in the image, SQLite 3.46.1, and on 3.55.0]
- Neither the image's SQLite nor 3.55.0 has `uuid()` ("no such function: uuid");
  `randomblob(16)` gives a 16-byte BLOB. [observed: `uuid_fn.py` in the
  image, SQLite 3.46.1, and on 3.55.0] UUID functions exist only as the `uuid.c` extension added in
  3.31.0. [source: sqlite-releases] (3.31.0, item 14)

### Python's uuid6, uuid7 and uuid8

- `uuid.uuid6()`, `uuid.uuid7()` and `uuid.uuid8()` and the constants
  `NIL` and `MAX` were added in Python 3.14, "as specified in RFC 9562".
  [source: py-whatsnew-314] [source: py-uuid] All five exist in Python
  3.15.1 and 3.15.3. [observed: `uuid_blob.py` in the image, SQLite 3.46.1, and on 3.55.0]
- `uuid7()` embeds "a 48-bit timestamp and use[s] a 42-bit counter to
  guarantee monotonicity within a millisecond"; `UUID.time` gives that
  timestamp in milliseconds since the Unix epoch. `uuid6()` is "an
  alternative to uuid1() to improve database locality" and uses
  `getnode()`, the hardware address, unless given a node. `uuid8()`'s
  parts are by default not from a CSPRNG. [source: py-uuid]
- The source of `uuid7()` in Python 3.15.1 takes `time.time_ns()`, keeps
  the last millisecond and counter in module globals, increments the
  counter within a millisecond, moves the timestamp to the last one plus
  one if the clock went backwards, and draws the counter seed and the
  32-bit tail from `os.urandom`; the comment calls the counter "Method 1 of
  RFC 9562, §6.2". [observed: `inspect.getsource(uuid.uuid7)` in `uuid_blob.py`, Python 3.15.1 in the image and uv's 3.15.3, the same text; a reading of the source, not a test] It
  follows that the guarantee covers one process from its start, not two
  processes or a restart with the clock behind; that was not tested.
- Observed: 200,000 calls in one process gave strictly increasing values,
  up to 715 within one millisecond; neighbours within one millisecond
  differed by one in the counter and in the random tail. [observed: `uuid_blob.py` in the
  image, SQLite 3.46.1, and on 3.55.0]

### RFC 9562 on UUIDv7

- UUIDv7 puts the Unix time in milliseconds in the top 48 bits and fills
  the other 74, apart from the UUID version and variant fields, with
  random bits, or with
  an optional sub-millisecond fraction and an optional counter followed by
  random bits; "Implementations SHOULD utilize UUIDv7 instead of UUIDv1 and
  UUIDv6 if possible." [source: rfc9562] (§5.7)
- Monotonicity "is the backbone of time-based sortable UUIDs"; one node
  needs only a timestamp that increases, and an implementation generating
  batches SHOULD use a counter or extra clock precision. A counter rollover
  MUST NOT knowingly produce a duplicate. [source: rfc9562] (§6.1, §6.2)
- The RFC "makes no requirement or guarantee about how close the clock
  value needs to be to the actual time". [source: rfc9562] (§6.1)
- UUIDv6 and UUIDv7 "sort as opaque raw bytes", are "lexicographically
  sortable while in the textual representation", and give "greater
  database-index locality", by "one order of magnitude or more" against
  random inserts. [source: rfc9562] (§6.11)
- UUIDs are to be treated "as opaquely as possible". [source: rfc9562]
  (§6.12)
- RFC 9562 names database keys as a motivation, and says "Applications
  using a monolithic database may find using database-generated UUIDs (as
  opposed to client-generated UUIDs) provides the best UUID monotonicity",
  and that name-based UUIDs make poor primary keys. [source: rfc9562]
  (§2.1, §6.13)
- On what a UUIDv7 reveals: "Timestamps embedded in the UUID do pose a very
  small attack surface. The timestamp in conjunction with an embedded
  counter does signal the order of creation for a given UUID and its
  corresponding data"; "If UUIDs are required for use with any security
  operation within an application context in any shape or form, then
  UUIDv4 (Section 5.4) SHOULD be utilized." UUIDs "MUST NOT be used as
  security capabilities". [source: rfc9562] (§8)
- Implementations SHOULD use a CSPRNG for the random parts. [source:
  rfc9562] (§6.9)

### Moments in SQLite

- SQLite stores a moment as ISO-8601 TEXT, as a REAL Julian day number, or
  as an INTEGER or fractional Unix time; the functions accept TEXT and
  Julian days directly, and Unix time with the `unixepoch` or `auto`
  modifier. [source: sqlite-datefunc] (§1)
- The accepted text forms are `YYYY-MM-DD`, with an optional time after a
  space or a `T`, seconds with "one or more digits" of fraction, and an
  optional `[+-]HH:MM` or `Z`, which is subtracted to reach UTC; "SQLite
  only supports the ones specifically enumerated". Internally all is UTC.
  [source: sqlite-datefunc] (§2) Observed: `'2026-12-21T10:00:00+01:00'`
  gave `'2026-12-21 09:00:00'`; `'… 10:00:00 +01:00'` (a space before the
  offset) was also accepted; `+0100` without the colon and the basic form
  `20261221T100000` gave NULL; `'2026-02-30'` gave `'2026-03-02
  00:00:00'`, not NULL, and `'2026-13-01'` gave NULL. [observed:
  `dates.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `datetime()` returns text with a space and no offset, and `'now'` is
  the same throughout one `sqlite3_step()` [source: sqlite-datefunc] (§1,
  §2); 50,000 rows of one statement gave one `strftime('%f','now')`. [observed: `dates.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- DEFAULT CURRENT_TIMESTAMP stores the current UTC time as text
  "YYYY-MM-DD HH:MM:SS", without fractional seconds. [source:
  sqlite-createtable] (§3.2)
- `unixepoch()` was added in 3.38.0, the `subsec` (`subsecond`) modifier
  in 3.42.0, `timediff()` in 3.43.0, `ceiling` and `floor` in 3.46.0, and
  `end of` and negative `weekday` in 3.54.0. [source: sqlite-releases]
  So the image's 3.46.1 has `subsec` and `timediff()`; `end of month`
  and `weekday -1` returned NULL on 3.46.1 and 3.53.1, and `'2026-12-31'`
  and `'2026-12-21'` (a Monday) on 3.55.0. [observed:
  `dates.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `subsec` raises `datetime()`, `time()`, `unixepoch()` and strftime's
  `%s` from seconds to milliseconds, "but this might increase to a higher
  resolution in future releases"; `unixepoch('subsec')` is then REAL.
  "only the first three digits are significant to the result" of a
  fraction. [source: sqlite-datefunc] (§2, §3)
- Inputs and outputs of `datetime(x, 'subsec')` on all three releases: `.1234`
  to `.123`, `.1235` to `.124`, `.0005` to `.001`, `.0004` to `.000`,
  `.9989` to `.999`; but `.9995` and `.9999` gave `09:00:01.000` on 3.46.1
  and `09:00:00.999` on 3.53.1 and 3.55.0, and `strftime('%f')` of
  `.9999` gave `01.000` and `00.999` likewise. `strftime('%f')` of `.1235` gave `00.123`.
  The `.1235` result goes against "only the first three digits are
  significant". No release note found explains the 3.46.1 rollover. [observed: `check_coerce.py` and `precision.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- 20,000 random millisecond moments between 2020 and 2040 survived a round
  trip through REAL `julianday()`, through REAL `unixepoch(…,'subsec')`,
  and from integer milliseconds through `/ 1000.0` and `'unixepoch'`, with
  no mismatch at the millisecond. [observed: `precision.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Text moments compare as text: `'2026-12-21T09:00:00Z' <
  '2026-12-21 10:00:00'` is false, because a literal T sorts after a space,
  and `'2026-12-21T10:00:00+01:00' < '2026-12-21T09:30:00Z'` is false
  although the first is earlier. [observed: `dates.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `localtime` and `utc` use the C library's `localtime_r()`, and are
  undefined when the value to their left is
  not in the zone they assume; since 3.46.0 they are no-ops when SQLite
  knows the value is already in that zone. Every day is 86,400 seconds; no
  leap seconds. [source: sqlite-datefunc] (§3, §5) [source:
  sqlite-releases] (3.46.0) Observed: in either container, with no time zone set,
  `localtime` left the value as it was; on the host at +01:00 it added an hour.
  [observed: `dates.py`, SQLite 3.46.1 in the image and 3.55.0 in the uv
  container, neither with a time zone set, and 3.53.1 on the host at +01:00]
- The page says "Modifiers are case sensitive", giving `"SUBSECOND"` as an
  example of an error. [source: sqlite-datefunc] (§3.1) Observed on all three
  releases: `'SUBSEC'`, `'SUBSECOND'`, `'Subsec'`, `'Start Of Day'`,
  `'START OF MONTH'`, `'+1 HOURS'` and `'UNIXEPOCH'` all worked.
  [observed: `precision.py` and `check_coerce.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Python's sqlite3 adapters and converters

- Without adapters, `None`, `int`, `float`, `str` and `bytes` map to NULL,
  INTEGER, REAL, TEXT and BLOB, and back. [source: py-sqlite3] (SQLite and
  Python types)
- The default adapters (`date` and `datetime` to ISO 8601 text) and
  converters (declared "date" and "timestamp") "are deprecated as of
  Python 3.12"; the "timestamp" converter truncates to microseconds and
  "ignores UTC offsets in the database and always returns a naive
  datetime.datetime object". The documentation offers recipes instead.
  [source: py-sqlite3] (Default adapters and converters) [source:
  py-whatsnew-312] They are still present in Python 3.15; the 3.15
  release notes for `sqlite3` name the command-line interface and API
  clean-ups, not the adapters. [source: py-whatsnew-315]
- Observed on Python 3.15.1, 3.15.2 and 3.15.3: binding a `datetime` with no
  adapter registered stores `'2026-12-21 10:00:00.123456'` (`'…+01:00'` if
  aware) and emits one `DeprecationWarning` per bound value, "The default
  datetime adapter is deprecated as of Python 3.12; see the sqlite3
  documentation for suggested replacement recipes". Reading a `timestamp` column with
  `PARSE_DECLTYPES` returned a naive `datetime` for
  `'2026-12-21 10:00:00.123456+01:00'`, dropping the offset, with a
  "default timestamp converter is deprecated" warning; for
  `'2026-12-21T10:00:00'` it raised `ValueError: not enough values to
  unpack`. A registered adapter replaced the default with no warning.
  [observed: `dates.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `detect_types` is off by default. `PARSE_DECLTYPES` looks up a converter
  by the first word of a column's declared type, and an expression such as
  `MAX(p)` has none; `PARSE_COLNAMES` takes the name in brackets in a
  column alias. A converter receives `bytes`, and names match
  case-insensitively. [source: py-sqlite3] (connect(), PARSE_DECLTYPES,
  register_converter)
- In a STRICT table the declared type can only be one of the six, so a
  converter keyed on `timestamp` or `date` cannot be reached through
  `PARSE_DECLTYPES`. Observed: a converter registered as `TEXT` ran for a
  STRICT `TEXT` column, that is for every TEXT column; an alias `AS "at
  [moment]"` with `PARSE_COLNAMES` ran a converter named `moment`; and
  `max(at)` returned plain text. [observed: `check_coerce.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `datetime.fromisoformat()` read both SQLite's `'2026-12-21 09:00:00'` (as
  a naive value) and `'2026-12-21T09:00:00.123Z'` (as UTC), and
  `isoformat()` of an aware UTC value writes `+00:00`, not `Z`.
  [observed: `dates.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

## Where this project departs from the subject

It does not: identifiers and moments have the forms observed here
([Storage](../storage.md), Values).

## Not covered

- Whether `uuid.uuid7()` stays ordered across threads in a free-threaded
  build, across several processes, or across a restart after the clock was
  set back: its source has no lock and keeps its state per process. A test
  with threads, and one with two processes, would settle it.
- Why sub-millisecond input near the end of a second rolls over on 3.46.1
  and not on 3.53.1 or 3.55.0; no release note was found to say so.
- Insert and lookup speed and index depth of BLOB against TEXT keys.
- The build options of Debian's `libsqlite3-0` and of uv's Python.
- The scripts in the markers are in the working notes on issue #390, not in
  this repository; each is short enough to rewrite from its claim.
