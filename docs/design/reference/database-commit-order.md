---
type: Reference
title: Commit order and sequence numbers in SQLite, with PostgreSQL for contrast
description: Whether a number a database assigns inside a write transaction is committed in the order of that number, so that a reader asking for everything after N never misses a row; SQLite's single writer, snapshot reads, AUTOINCREMENT, backups and data_version; Python's sqlite3 transactions; PostgreSQL sequences and NOTIFY.
subject_version: "SQLite 3.53.1 (Python 3.15.2's sqlite3) and the sqlite.org documentation of 19 December 2026; PostgreSQL 19 documentation"
valid_for: "SQLite 3.x; PostgreSQL 19"
generated:
  by: process:researching-references
  at: 2026-12-19T14:00:00+01:00
stale_after: 2027-12-19T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-19T14:30:00+01:00
status: stable
sources:
  - id: sqlite-wal
    title: SQLite, "Write-Ahead Logging" (§2.2 Concurrency)
    resource: https://www.sqlite.org/wal.html
    accessed: 2026-12-19
  - id: sqlite-isolation
    title: SQLite, "Isolation In SQLite"
    resource: https://www.sqlite.org/isolation.html
    accessed: 2026-12-19
  - id: sqlite-transaction
    title: SQLite, "Transaction" (read versus write transactions; DEFERRED, IMMEDIATE, EXCLUSIVE)
    resource: https://www.sqlite.org/lang_transaction.html
    accessed: 2026-12-19
  - id: sqlite-autoinc
    title: SQLite, "SQLite Autoincrement"
    resource: https://www.sqlite.org/autoinc.html
    accessed: 2026-12-19
  - id: sqlite-pragma
    title: SQLite, "Pragma statements", PRAGMA data_version
    resource: https://www.sqlite.org/pragma.html#pragma_data_version
    accessed: 2026-12-19
  - id: sqlite-backup
    title: SQLite, "Using the SQLite Online Backup API"
    resource: https://www.sqlite.org/backup.html
    accessed: 2026-12-19
  - id: py-sqlite3
    title: Python 3.15 documentation, sqlite3 (transaction control)
    resource: https://docs.python.org/3.15/library/sqlite3.html#transaction-control
    accessed: 2026-12-19
  - id: pg-createsequence
    title: PostgreSQL 19, CREATE SEQUENCE (Notes)
    resource: https://www.postgresql.org/docs/current/sql-createsequence.html
    accessed: 2026-12-19
  - id: pg-notify
    title: PostgreSQL 19, NOTIFY
    resource: https://www.postgresql.org/docs/current/sql-notify.html
    accessed: 2026-12-19
---

# Commit order and sequence numbers in SQLite, with PostgreSQL for contrast

A design that appends every write to a log, numbers each entry, and lets a
reader ask for "everything after N" is only correct if no entry numbered N+1
is ever visible while N is still uncommitted; otherwise a reader that saw
N+1 skips N for good. This page records what decides that in SQLite, which
the product spec names (section 12), and in PostgreSQL, for contrast. The
database is SQLite: decision 0007 chose it, from research issue #310.

## Scope

- Covers: how many writers run at once, what a reader sees, how
  AUTOINCREMENT numbers rows, what a rollback and a restore do to the
  numbers, how a process learns of another connection's commit, and when
  Python's `sqlite3` begins a transaction; PostgreSQL sequences and NOTIFY.
- Does not cover: performance, the choice of database, schema migrations;
  which commits survive a power loss, which is in
  [sqlite-commit-durability.md](sqlite-commit-durability.md).
- Depended on by: `src/whatshisname/storage/changes.py` and
  [`docs/design/storage.md`](../storage.md), Writing. Informed research issues
  #13 and #310.

## Claims

### SQLite: one writer, snapshot reads

- "Since there is only one WAL file, there can only be one writer at a
  time." [source: sqlite-wal] (§2.2)
- "SQLite implements serializable transactions by actually serializing the
  writes. There can only be a single writer at a time." [source:
  sqlite-isolation]
- In WAL mode a read transaction sees an unchanging snapshot as of its
  start, "readers do not block writers and a writer does not block readers",
  and a reader sees only complete committed transactions. [source:
  sqlite-wal] (§2.2, advantages) [source: sqlite-isolation]
- `BEGIN IMMEDIATE` starts a write transaction at once and may fail with
  `SQLITE_BUSY` if another is active; a `DEFERRED` transaction that reads
  first and writes later may fail to upgrade with `SQLITE_BUSY`. `EXCLUSIVE`
  and `IMMEDIATE` are the same in WAL mode. [source: sqlite-transaction]

### SQLite: AUTOINCREMENT numbers

- Without AUTOINCREMENT, a rowid is usually one more than the largest in
  use, and may be reused once the row with the largest is deleted. [source:
  sqlite-autoinc]
- With AUTOINCREMENT, a new rowid is larger than any that has ever existed
  in the table; "only ROWID values from previous transactions that were
  committed are considered. ROWID values that were rolled back are ignored
  and can be reused." The values are monotonically increasing, not
  necessarily sequential. [source: sqlite-autoinc]
- The high-water mark lives in the ordinary table `sqlite_sequence`.
  [source: sqlite-autoinc]
- No page states that rowids are committed in rowid order. It follows from
  the single writer and from AUTOINCREMENT counting only committed rows:
  each committed transaction's numbers are above every earlier commit's, and
  a rolled-back number was never visible to a reader. This is an inference.
- Eight threads each writing 200 log rows in `BEGIN IMMEDIATE` transactions
  left 1,600 rows numbered 1 to 1,600 with no gap, and a rolled-back insert's
  number was handed to the next insert. A reader tailing "seq greater than the
  last seen" against six concurrent writers for five seconds saw 14,612 and 14,619 rows in two runs
  and never a gap. [observed: `sqlite_order.py` and `reader_gap.py`, run with
  `uv run` on Python 3.15.2 and SQLite 3.53.1, 19 December 2026; the scripts
  are in the working notes on issue #13]

### SQLite: backups and notification

- A completed online backup is "a bit-wise identical copy of the source
  database as it was when the copying commenced". [source: sqlite-backup]
- So a restored backup carries the `sqlite_sequence` of the moment it was
  taken, and new rows are numbered from there: numbers a client saw after
  the backup are handed out again for different rows. The docs are silent;
  this follows from the two claims above.
- Both inferences were later observed, and one qualified, in
  [sqlite-backup-and-blobs.md](sqlite-backup-and-blobs.md): a restored
  backup hands AUTOINCREMENT numbers out again; and a step-wise backup that
  another connection's commit restarts holds the state at its last restart,
  so "when the copying commenced" is the start of the last pass, not of the
  first call. [sqlite-schema-migrations.md](sqlite-schema-migrations.md)
  adds that a 12-step table rebuild loses AUTOINCREMENT's high-water mark
  unless `sqlite_sequence` is carried forward.
  [observed: the scripts of those two pages, python:3.15-slim with SQLite 3.46.1, 21 December 2026, and uv's managed Python 3.15.3 with SQLite 3.55.0, 22 December 2026]
- `PRAGMA data_version` changes between two reads on one connection if
  another connection committed in between, including one in another process;
  it does not change for the connection's own commits, and its value means
  nothing across connections. [source: sqlite-pragma]
- SQLite has no way to push a commit to another connection; a process
  learns of other processes' commits only by reading. Not stated as such in
  the documentation read; no notification API was found in the pages above.
  [unverified] The C API index would settle it (`sqlite3_update_hook` covers
  only the same connection).

### Python's sqlite3

- `Connection.autocommit` defaults to `LEGACY_TRANSACTION_CONTROL`, and
  "the default will change to False in a future Python release". [source:
  py-sqlite3]
- With `autocommit=False` a transaction is always open, and "sqlite3 uses
  BEGIN DEFERRED statements when opening transactions"; a long-lived
  connection therefore holds its read snapshot until it commits or rolls
  back. [source: py-sqlite3]

### PostgreSQL, for contrast

- "Because nextval and setval calls are never rolled back, sequence objects
  cannot be used if 'gapless' assignment of sequence numbers is needed."
  [source: pg-createsequence] (Notes)
- With several writers, a transaction can take a lower number and commit
  after one that took a higher; the docs describe the order numbers are
  generated, not committed. That a tailing reader can then skip a row is an
  inference, not a documented statement.
- NOTIFY is delivered only when the transaction commits, and "messages from
  different transactions are delivered in the order in which the
  transactions committed". [source: pg-notify]

## Where this project departs from the subject

It does not: SQLite numbers each change under its one write lock
([Storage](../storage.md), Writing).

## Not covered

- Whether SQLite's ordering holds with several processes writing one file:
  the single-writer claim says so, but the observation ran threads in one
  process, which is what decision 0003 allows.
- How PostgreSQL would number a log in commit order (an advisory lock, or
  logical decoding): not needed, since decision 0007 chose SQLite.
