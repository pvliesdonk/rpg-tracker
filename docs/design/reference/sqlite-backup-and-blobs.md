---
type: Reference
title: Copying, restoring and checking an SQLite database while the server runs, with BLOB limits
description: SQLite's online backup API and Python's Connection.backup, VACUUM INTO, why an ordinary file copy is unsafe, WAL checkpoints, the CLI's .backup, sqlite3_rsync and Litestream; what a restore is and what it does to AUTOINCREMENT and to an open connection; whether anything marks a restored file or deleted content survives in a copy; BLOB limits and incremental BLOB I/O, and what one copy covers when pictures are in the database or beside it.
subject_version: "SQLite 3.46.1 (Debian 3.46.1-7+deb13u2) in python:3.15-slim, Python 3.15.1 on a stale local tag (21 December 2026) and Python 3.15.3 at the Dockerfile's digest sha256:b70a7fb3 (22 December 2026); SQLite 3.55.0 in uv's managed CPython 3.15.3 in ghcr.io/astral-sh/uv:0.13.17-trixie-slim (sha256:9de07888, 22 December 2026); host contrast SQLite 3.53.1 with Python 3.15.2; sqlite.org documentation of 21 and 22 December 2026 (release 3.55.0); CPython 3.15 branch; Litestream v0.5.21"
valid_for: "SQLite 3.x, observed on 3.46.1 and 3.55.0; Python 3.15, Debian's python:3.15-slim and uv 0.13's managed CPython; Litestream 0.5.x"
generated:
  by: process:researching-references
  at: 2026-12-22T08:41:20+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:41:59+01:00
status: stable
sources:
  - id: sqlite-backup
    title: SQLite, "SQLite Backup API" (Using the SQLite Online Backup API, §1, §3.1)
    resource: https://www.sqlite.org/backup.html
    accessed: 2026-12-21
  - id: sqlite-backup-api
    title: SQLite C Interface, "Online Backup API" (sqlite3_backup_init, _step, _finish)
    resource: https://www.sqlite.org/c3ref/backup_finish.html
    accessed: 2026-12-21
  - id: sqlite-vacuum
    title: SQLite, "VACUUM" (§2.1 VACUUM with an INTO clause, §3 How VACUUM works)
    resource: https://www.sqlite.org/lang_vacuum.html
    accessed: 2026-12-22
  - id: sqlite-changes
    title: SQLite, "Release History" (3.27.0, 3.40.0)
    resource: https://www.sqlite.org/changes.html
    accessed: 2026-12-21
  - id: sqlite-howtocorrupt
    title: SQLite, "How To Corrupt An SQLite Database File" (§1.2, §1.4, §2.2, §2.5)
    resource: https://www.sqlite.org/howtocorrupt.html
    accessed: 2026-12-21
  - id: sqlite-wal
    title: SQLite, "Write-Ahead Logging" (§2.1, §3.2, §4, §6, §11)
    resource: https://www.sqlite.org/wal.html
    accessed: 2026-12-21
  - id: sqlite-walcp
    title: SQLite C Interface, "Checkpoint a database" (sqlite3_wal_checkpoint_v2)
    resource: https://www.sqlite.org/c3ref/wal_checkpoint_v2.html
    accessed: 2026-12-21
  - id: sqlite-cli
    title: SQLite, "Command Line Shell For SQLite" (.help listing)
    resource: https://www.sqlite.org/cli.html
    accessed: 2026-12-21
  - id: sqlite-shell-src
    title: SQLite source, src/shell.c.in on trunk at commit cf1d625afa24 (2026-12-21), the .backup and .restore commands
    resource: https://github.com/sqlite/sqlite/blob/cf1d625afa24915d9bb04e0d0703c37938e1335a/src/shell.c.in
    accessed: 2026-12-21
  - id: sqlite-rsync
    title: SQLite, "Database Remote-Copy Tool For SQLite" (sqlite3_rsync)
    resource: https://www.sqlite.org/rsync.html
    accessed: 2026-12-21
  - id: sqlite-limits
    title: SQLite, "Limits In SQLite" (Maximum length of a string or BLOB)
    resource: https://www.sqlite.org/limits.html
    accessed: 2026-12-22
  - id: sqlite-blobopen
    title: SQLite C Interface, "Open A BLOB For Incremental I/O" (sqlite3_blob_open)
    resource: https://www.sqlite.org/c3ref/blob_open.html
    accessed: 2026-12-21
  - id: sqlite-pragma
    title: SQLite, "Pragma statements" (application_id, user_version, data_version, secure_delete, wal_checkpoint)
    resource: https://www.sqlite.org/pragma.html
    accessed: 2026-12-22
  - id: sqlite-fileformat
    title: SQLite, "Database File Format" (§1.3 header, §2.6.3 sqlite_sequence)
    resource: https://www.sqlite.org/fileformat2.html
    accessed: 2026-12-22
  - id: sqlite-autoinc
    title: SQLite, "SQLite Autoincrement"
    resource: https://www.sqlite.org/autoinc.html
    accessed: 2026-12-21
  - id: py-sqlite3
    title: Python 3.15 documentation, sqlite3 (Connection.backup, Connection.blobopen, Blob)
    resource: https://docs.python.org/3.15/library/sqlite3.html
    accessed: 2026-12-21
  - id: cpython-backup
    title: CPython, Modules/_sqlite/connection.c on the 3.15 branch at commit 418817faed68, pysqlite_connection_backup_impl
    resource: https://github.com/python/cpython/blob/418817faed681e63fc71b75cf8c7714ac80f4b42/Modules/_sqlite/connection.c
    accessed: 2026-12-21
  - id: litestream-how
    title: Litestream, "How it works"
    resource: https://litestream.io/how-it-works/
    accessed: 2026-12-21
  - id: litestream-restore
    title: 'Litestream, "Command: restore"'
    resource: https://litestream.io/reference/restore/
    accessed: 2026-12-21
  - id: litestream-tips
    title: Litestream, "Tips & Caveats"
    resource: https://litestream.io/tips/
    accessed: 2026-12-21
  - id: litestream-releases
    title: Litestream releases on GitHub (benbjohnson/litestream)
    resource: https://github.com/benbjohnson/litestream/releases
    accessed: 2026-12-21
  - id: debian-patches
    title: Debian sources, sqlite3 3.46.1-7+deb13u2, debian/patches
    resource: https://sources.debian.org/api/src/sqlite3/3.46.1-7%2Bdeb13u2/debian/patches/
    accessed: 2026-12-21
---

# Copying, restoring and checking an SQLite database while the server runs, with BLOB limits

Decision [0007](../../decisions/0007-sqlite.md) keeps the notebook's data in
one SQLite file, and the domain model (section 7) asks that data and
pictures can be copied together, consistently, while the server runs. This
page records how SQLite and the tools around it copy a live database, what
restoring a copy does, and the limits of large binary values (BLOBs). When
pictures in the database become slow is on [its own
page](sqlite-pictures-at-scale.md). It records the world, not
the notebook's choice. [Commit order and sequence
numbers](database-commit-order.md) already covers the single writer,
snapshot reads and `data_version`; this page refines its backup claims.

## Scope

- Covers: the online backup API and Python's `Connection.backup`;
  `VACUUM INTO`; ordinary file copies and the `-wal` file; checkpoints; the
  CLI's `.backup`; `sqlite3_rsync` and Litestream as outside tools; what a
  restore is, what it does to AUTOINCREMENT and to a connection left open;
  marks inside the file that survive or change; BLOB size limits, incremental
  BLOB I/O, and what one copy covers.
- Does not cover: encryption of copies, off-site storage, retention,
  scheduling, PostgreSQL, the notebook's own export format.
- Depended on by: `src/whatshisname/storage/backups.py` and `restore.py`. Informs research issue #390 and the Pictures
  feature (the domain model, section 10, "A picture in the database or in a
  file beside it").
- Observations ran in the current image, `python:3.15-slim` with Debian's
  SQLite 3.46.1 (21 December, a stale local tag with Python 3.15.1; timings
  and new scripts on 22 December at the Dockerfile's digest, Python 3.15.3), and all
  again on 22 December in `ghcr.io/astral-sh/uv:0.13.17-trixie-slim` with
  uv's managed CPython 3.15.3 and SQLite 3.55.0. The builds also differ in
  compiler, compile options (only Debian's has `SECURE_DELETE`) and Python
  build, so a difference between them is not isolated to the version. A
  marker naming both versions means the run was made on both; where the
  results differ, the claim says how. Some runs were repeated on
  the host's SQLite 3.53.1. The scripts are in the working notes on issue #390, not in this repository.

## Claims

### The online backup API

- A completed backup makes the destination "a bit-wise identical copy of the
  source database as it was when the copying commenced". [source:
  sqlite-backup] (§1)
- The backup can run step by step: the source is read-locked only while a
  step reads it, so other connections can read and write between steps;
  the destination holds a write lock for the whole backup. [source:
  sqlite-backup-api]
- If another connection (or another process) writes the source between two
  steps, the next step restarts the backup; if the backup's own source
  connection writes, the destination is updated alongside and the backup
  goes on. "If the backup process is restarted frequently enough it may
  never run to completion". [source: sqlite-backup] (§3.1) [source:
  sqlite-backup-api]
- So a restarted step-wise backup is a snapshot as of its last restart, not
  as of its first call: "when the copying commenced" is the start of the pass
  that completed. An inference from the two claims above and the
  observation below.
- A restart starts over from page 1: with 100-page steps on a 10,000-page
  database, every rise in `remaining` went back to the whole file less one
  step. [observed: `backup_restarts.py`, SQLite 3.46.1 and 3.55.0]
- The same writer loop, alone, committed about 480 times a second in WAL
  mode (130 in rollback-journal mode) on 3.46.1, and about 270 (85) on
  3.55.0, both at `synchronous` FULL. [observed: `writer_rate.py`, two runs each, SQLite 3.46.1 and 3.55.0]
- Against that writer on another connection (a deliberately continuous
  load), each restart matched one of its commits, on both. On 3.46.1,
  100-page-step backups finished in seven of eight runs, after 2,515 to
  8,190 restarts in 6 to 19 s, one not after 20 s and 10,040 restarts; 5-page
  steps finished in two of four (3,692 and 3,893 restarts, 7.4 and 10.6 s).
  On 3.55.0, with about half the commits a second, all six 100-page and all
  three 5-page runs finished, after 270 to 5,126 restarts in 1.3 to 18.9 s.
  Every finished copy was consistent (two tables written in one database
  transaction had the same row count, `integrity_check` ok) and held the
  state of a moment shortly before the end.
  [observed: `backup_while_writing.py and backup_restarts.py`, SQLite 3.46.1 and 3.55.0]
- With a writer committing once a second, a 5-page-step backup paced to
  about 0.4 s a pass was restarted by one commit and then finished, in
  1.3 s, in each of five runs; paced to about 2 s a pass it restarted at
  each of 20 commits and had not finished after 20 seconds.
  [observed: `backup_same_connection.py`, SQLite 3.46.1 and 3.55.0] The rule these illustrate, an
  inference: a step-wise backup finishes only when one whole pass fits
  between two commits by other connections.
- Writes made through the backup's own source connection between steps
  (19 commits from the progress callback) caused no restart, and the copy
  held all 19 rows. [observed: `backup_same_connection.py`, SQLite 3.46.1 and 3.55.0]
- A one-step backup (`pages=-1`) of a 40 MB WAL-mode database took 0.2 to
  0.5 s while the other connection went on committing (12 to 29 commits
  meanwhile); the copy held the state at the backup's start. In
  rollback-journal mode the one-step backup waited for its read lock and
  then copied the latest state, in 0.2 to 1.9 s on 3.46.1 and 1.8 to 9.9 s
  on 3.55.0; a 100-page-step backup made 2 to 7 steps in 20 seconds, each
  waiting seconds for its lock (the connection had a 30 s busy timeout),
  restarted 1 to 6 times, and did not finish.
  [observed: `backup_while_writing.py`, three runs each, SQLite 3.46.1 and 3.55.0]
- `sqlite3_backup_step` returns `SQLITE_BUSY` or `SQLITE_LOCKED` when it
  cannot get a lock, which can be retried; `SQLITE_READONLY`, `SQLITE_NOMEM`
  and `SQLITE_IOERR_*` are fatal. In WAL mode a destination whose page size
  differs from the source's gives `SQLITE_READONLY`. [source:
  sqlite-backup-api]

### Observed for the backup command

These runs were made on 23 December 2026 with uv's CPython 3.15.3 and SQLite
3.55.0 on ext4, for issue #444. The scripts are in a comment there.

- A backup-API copy of a WAL-mode database says in its header that it is one
  too (bytes 18 and 19 are 2). The first statement read from it made a `-wal`
  and a `-shm` beside it; in a folder that may not be written to it did not
  open ("attempt to write a readonly database"), read-only or not. After
  `PRAGMA journal_mode = DELETE` on the connection that made the copy, the
  bytes were 1, nothing was made beside it, and it opened there both ways.
  [observed: `copy_modes.py`, SQLite 3.55.0] [pins: tests/storage/test_backups.py::test_a_backup_of_an_open_database_is_one_file_that_opens_by_itself]
- After that switch, the copy differed from the database only in its header:
  in bytes 18 and 19 (the journal mode) and 40 to 43 (the schema cookie,
  which was 1 in every copy and the number of layout changes in the
  database); once the database's own journal mode had changed too, also in
  24 to 27 (the file change counter) and 92 to 95 (the counter for which
  the SQLite version at 96 is valid). What the fields are: [source:
  sqlite-fileformat] (§1.3). [observed: `differ.py`, in the body of #445's
  second pull request, SQLite 3.55.0] [pins: tests/storage/test_data_folder.py::test_a_start_that_keeps_failing_makes_one_backup]
- `PRAGMA quick_check` of a 2 GB copy just written, so partly in the
  operating system's memory, took 2.0 and 2.2 s; making the copy took 31 and
  38 s. [observed: `copy_modes.py`, SQLite 3.55.0]
- A connection opened with `mode=ro` to a WAL-mode database nobody else had
  open left a `-wal` and a `-shm` behind when it closed; one with `mode=rw`
  removed them. [observed: `copy_modes.py`, SQLite 3.55.0] [pins: tests/storage/test_data_folder.py::test_a_backup_of_a_folder_is_made_beside_its_database]
- While another connection kept the source locked, `Connection.backup` waited
  its connection's busy timeout, called `progress` with `SQLITE_BUSY`, and
  tried again, without end; an exception from `progress` ended it.
  [observed: `copy_modes.py`, SQLite 3.55.0] [pins: tests/storage/test_backups.py::test_a_locked_database_ends_the_backup]
- A process killed during the one step left part of the copy, with a
  `-journal` beside it. [observed: `kill.py`, three runs, SQLite 3.55.0]

### Python's Connection.backup

- `Connection.backup(target, *, pages=-1, progress=None, name='main',
  sleep=0.250)` "works even if the database is being accessed by other
  clients or concurrently by the same connection"; `pages` of 0 or less
  copies the whole database in one step, and `progress` is called with the
  status, the pages remaining and the total. [source: py-sqlite3]
- CPython loops over `sqlite3_backup_step` with the GIL released during each
  step, calls `progress` after every step, and sleeps `sleep` seconds only
  after `SQLITE_BUSY` or `SQLITE_LOCKED`; between successful steps it does
  not pause. An exception raised in `progress` abandons the backup. It never
  reports a restart as such; a rise in `remaining` is the only sign.
  [source: cpython-backup]

### VACUUM INTO

- `VACUUM INTO` was added in SQLite 3.27.0, and from 3.40.0 it honours
  `PRAGMA synchronous`. [source: sqlite-changes]
- It writes "a consistent snapshot of the original database" into a new
  file with "the same logical content", fully vacuumed; it is "an
  alternative to the backup API for generating backup copies of a live
  database". The copy is minimal in size and keeps no deleted content; the
  backup API "uses fewer CPU cycles and can be executed incrementally".
  [source: sqlite-vacuum] (§2.1)
- The target must not exist or must be empty. An interruption can leave the
  copy incomplete and corrupt; with `synchronous` NORMAL or FULL the copy is
  synced once written. Plain `VACUUM` is a write operation; `VACUUM INTO` is
  not. VACUUM may change the rowids of tables without an explicit
  `INTEGER PRIMARY KEY`. [source: sqlite-vacuum] (§2.1, §3)
- In WAL mode `VACUUM INTO` of a 40 MB database took 0.13 to 0.3 s while the
  writer went on committing; the copy held the state at its start, kept
  `sqlite_sequence`, `application_id` and `user_version`, had no free pages
  (4,908 or 4,909 pages against the source's 9,805, of which about 4,792
  free) and came back in `journal_mode=delete`, not WAL. In rollback-journal
  mode it waited for its lock and then copied the latest state: 0.8 to
  19.8 s over five runs on 3.46.1, 6.4 to 36 s over three on 3.55.0; the
  longest gap between the writer's commits was up to 0.24 s on 3.46.1 and
  0.19 to 0.72 s on 3.55.0, against 0.07 to 0.08 s in WAL mode on both. A
  second `VACUUM INTO` the same path failed with "output file already
  exists". [observed: `vacuum_into_while_writing.py`, SQLite 3.46.1 and 3.55.0]
- On a Python connection opened with `autocommit=False`, which always has a
  database transaction open, `VACUUM INTO` failed with "cannot VACUUM from
  within a transaction"; on a default (legacy) connection it worked.
  `Connection.backup` worked from and into `autocommit=False` connections,
  but into one holding an uncommitted write it failed with "destination
  database is in use". [observed: `autocommit_false.py`, SQLite 3.46.1 and 3.55.0]

### Copying the file

- Copying the database file while a database transaction is in progress can
  produce "some old and some new content, and thus be corrupt"; a file copy
  is safe "as long as there are no transactions in progress while the copy
  is taking place". The safe ways for a live database are `sqlite3_rsync`,
  `VACUUM INTO` and the backup API. [source: sqlite-howtocorrupt] (§1.2)
- The `-wal` file "is part of the persistent state of the database and
  should be kept with the database if the database is copied or moved";
  separated from it, committed database transactions may be lost or the
  file corrupted. [source: sqlite-wal] (§4) Copying a database file
  without its rollback journal, and overwriting a database file without
  deleting its hot journal file (SQLite's term for one still needed for
  recovery), are both listed as likely to corrupt. [source:
  sqlite-howtocorrupt] (§1.4)
- A thread that opens, reads and closes the database file outside SQLite, in
  a process that has SQLite connections to it, cancels those connections'
  POSIX advisory locks, which can let two writers in at once. SQLite 3.51.0
  added defences for WAL mode across processes, "not a cure-all". [source:
  sqlite-howtocorrupt] (§2.2) So 3.55.0 has them and 3.46.1 does not.
- With 100 rows committed in WAL mode and no checkpoint yet, a copy of the
  main file alone had no table at all; with its `-wal` copied too it held all
  100 rows (no writer was running). After `PRAGMA wal_checkpoint(TRUNCATE)`
  the main file alone held all 100. Same on SQLite 3.53.1.
  [observed: `copy_file_wal.py`, SQLite 3.46.1 and 3.55.0]
- A slow copy, simulated as the main file first and the `-wal` later, with
  one database transaction (update all 3,000 rows to v2, insert one) and a
  checkpoint in between, gave a copy that passed `integrity_check` and held
  2,948 rows at v1, 12 at v2 and 40 at v3, 3,000 rows instead of 3,001:
  part of one database transaction, silently. [observed: `copy_file_slow.py`, SQLite 3.46.1 and 3.55.0]

- `Connection.backup` from a damaged file raised a `sqlite3.DatabaseError`
  with `sqlite_errorcode` `SQLITE_CORRUPT` for a file cut off anywhere, in its
  header included, and for a lost first page, and `SQLITE_NOTADB` for a lost
  header. A lost page further on was copied without an error, and only
  `quick_check` of the copy found it. [observed: a table of 200 rows damaged in
  eight ways, SQLite 3.55.0, 24 December 2026]
  [pins: tests/storage/test_restore.py::test_a_damaged_database_is_kept_as_it_is_and_replaced]

### Checkpoints

- In WAL mode commits are appended to the `-wal` file; a checkpoint moves
  them into the main file, automatically by default once the WAL reaches
  1,000 pages (`DEFAULT_WAL_AUTOCHECKPOINT=1000` in both builds). A
  long-running reader stops a checkpoint from completing, and with readers
  always present the WAL grows without bound. The last connection to close
  checkpoints and deletes the `-wal` and `-shm` files. [source: sqlite-wal]
  (§2.1, §6) [observed: `env.py (PRAGMA compile_options)`, SQLite 3.46.1 and 3.55.0]
- After a process ended without closing, that holds for the next connection
  that reads the database and closes: the rows that were only in the `-wal`
  were then in the main file, and `-wal` and `-shm` were gone. While a second
  connection was open, closing the first left both. [observed: a copy of all
  three files of an open database, opened by one and by two connections,
  Python's `sqlite3`, SQLite 3.55.0, 24 December 2026]
  [pins: tests/storage/test_restore.py::test_what_a_killed_server_left_in_its_log_is_kept_and_not_mixed_in,
  tests/storage/test_restore.py::test_nothing_is_put_back_while_another_program_has_the_database_open]
- A checkpoint is PASSIVE (never waits, may not finish), FULL, RESTART or
  TRUNCATE (each waits for the writer and blocks new ones; TRUNCATE also
  empties the WAL); `PRAGMA wal_checkpoint(MODE)` runs one from SQL.
  [source: sqlite-walcp] [source: sqlite-pragma]
- The "WAL-reset bug", a race between two connections checkpointing and
  writing at once that can corrupt a WAL-mode database, is "likely present"
  from 3.7.0 through 3.51.2, fixed in 3.51.3 (backports: 3.44.6, 3.50.7),
  rare and "not an emergency". [source:
  sqlite-wal] (§11) 3.55.0 is past the fix. 3.46.1 is in that range; Debian's patch list
  for 3.46.1-7+deb13u2 has no patch named for it. [source: debian-patches] Whether one of those patches carries it is
  [unverified]; Debian's changelog or security tracker would settle it.

### The CLI's .backup, sqlite3_rsync

- The CLI has `.backup ?DB? FILE`, `.save` (an alias) and `.restore ?DB?
  FILE`. [source: sqlite-cli] On trunk, `.backup` calls the backup API in
  100-page steps and stops at the first result that is not `SQLITE_OK`, so a
  busy source fails it rather than waiting; `.restore` retries
  `SQLITE_BUSY` three times, 100 ms apart. [source: sqlite-shell-src] This is
  trunk source, not either image's CLI.
- Neither image has a `sqlite3` or `sqlite3_rsync` program, only the
  library. [observed: `command -v sqlite3` in python:3.15-slim (Debian 13.7)
  and `command -v sqlite3 sqlite3_rsync` in the uv image]
- `sqlite3_rsync ORIGIN REPLICA` (from 3.47.0: older than 3.55.0, newer than
  3.46.1) makes REPLICA "a fully-consistent snapshot of ORIGIN at an instant in
  time" while both are live, locally or over SSH. [source: sqlite-rsync] [source: sqlite-howtocorrupt] (§1.2)

### Litestream

- Litestream is a separate process that streams an SQLite database's WAL
  pages to a replica (object storage, SFTP, a local path and others) for
  disaster recovery; it holds a long database read transaction so that it controls
  checkpoints, and packages new pages into LTX files numbered by a TXID that
  may span several database transactions. [source: litestream-how] It
  works only in WAL mode, needs the application to set `busy_timeout`, and
  replicates asynchronously, every second by default, so a crash loses the
  writes not yet sent. [source: litestream-tips]
- The current release is v0.5.21, of 15 December 2026; v0.5 replaced v0.3's
  "generations" and shadow WAL files with TXID-based LTX files. [source:
  litestream-releases] [source: litestream-how]
- `litestream restore` writes a new file from the latest snapshot plus the
  later LTX files in TXID order, or up to `-txid` or `-timestamp`; it runs
  only if the output file does not exist (`-force` overwrites), and restore
  points are LTX file boundaries, which coarsen as retention prunes them.
  [source: litestream-restore] [source: litestream-how]
- Litestream copies SQLite databases; nothing read describes it copying
  other files, such as pictures kept beside the database. [unverified]
  Its "Replicating Directories" guide, not read, would settle it.

### Deleted content in a copy

- With `secure_delete` on, SQLite "overwrites deleted content with zeros";
  its default comes from the `SQLITE_SECURE_DELETE` compile-time option
  "and is normally off". [source: sqlite-pragma]
- It defaulted to on in Debian's 3.46.1 build and off in the uv image's
  3.55.0. With a 30 KB BLOB deleted and checkpointed, its bytes were
  gone from the file on 3.46.1; on 3.55.0 they stayed in the free pages and
  so in a backup-API copy, a bit-for-bit copy of the file, but not in a
  `VACUUM INTO` copy. [observed: `secure_delete.py`, SQLite 3.46.1 and 3.55.0, 22 December 2026]

### What a restore is

- Restoring by replacing the file, with no connection open and no `-wal` or
  `-shm` left at the path, gave exactly the backup's content.
  [observed: `restore_wal_leftover.py, case 3`, SQLite 3.46.1 and 3.55.0]
- A restore through the backup API, from the copy into the live database
  (what the CLI's `.restore` does), worked with another connection open:
  that connection then saw the restored rows and its `data_version` changed;
  the file's inode stayed the same. [observed: `restore_sequence.py, case B`, SQLite 3.46.1 and 3.55.0]
- Replacing the main file while a WAL-mode connection was still open, or
  after a process died without closing and left its `-wal` and `-shm`,
  silently mixed two databases: the old `-wal` was replayed over the
  restored file, which then held 3,062 or 3,063 rows, neither the backup's
  3,000 nor the live database's 2,950 or 2,951, and still passed
  `integrity_check`. The open connection kept reading and writing its old
  file with no error and with `data_version` unchanged. Same on SQLite 3.53.1
  (Python 3.15.2 on the host). [observed: `restore_wal_leftover.py, cases 1 and 2; restore_sequence.py, case C`, SQLite 3.46.1 and 3.55.0]
  [pins: tests/storage/test_restore.py::test_what_a_killed_server_left_in_its_log_is_kept_and_not_mixed_in,
  tests/storage/test_restore.py::test_a_restore_killed_at_any_step_leaves_the_old_database_or_the_new]
- Unlinking or renaming an open database file and putting a new one in its
  place is undefined behaviour: both share one `-wal` name. [source:
  sqlite-howtocorrupt] (§2.5) Litestream's tips say the same of a deleted
  and recreated database's `-wal`. [source: litestream-tips]

### AUTOINCREMENT after a restore

- `sqlite_sequence` is an ordinary table holding the largest integer key
  ever inserted into each AUTOINCREMENT table; new keys are larger than it.
  [source: sqlite-fileformat] (§2.6.3) [source: sqlite-autoinc]
- A backup taken at `seq` 10, after which the live file handed out 11 to 15,
  restored to `seq` 10, and the next insert got id 11 again, whether the
  restore replaced the file or went through the backup API. This confirms
  the inference in [commit order](database-commit-order.md). Same on
  SQLite 3.53.1. [observed: `restore_sequence.py, cases A and B`, SQLite 3.46.1 and 3.55.0]

### Does anything mark a restored file?

- `application_id` is a 32-bit integer at header offset 68 meant to say which
  application a file belongs to, so that `file(1)` can name it;
  `user_version` at offset 60 is free for the application. [source:
  sqlite-pragma] [source: sqlite-fileformat] (§1.3.14, §1.3.15) Neither is
  described as identifying one copy of a file; that it is not is a reading
  of these pages.
- The header's file change counter (offset 24) "might not be incremented on
  each transaction in WAL mode"; bytes 72 to 91 are "Reserved for
  expansion. Must be zero." The header table (§1.3) has no field for a
  per-file random identifier. [source: sqlite-fileformat] (§1.3, §1.3.6)
- `data_version` means something only between two reads on one
  connection. [source: sqlite-pragma]
- A random identifier stored in a table, `application_id` and `user_version`
  all came back unchanged after a restore, because the backup is a
  bit-for-bit copy of the file that carried them: nothing inside the file
  told the restored file from the original. What did change: the inode,
  when the file was replaced; `data_version` on a connection that stayed
  open through a backup-API restore; and the restored `seq`, lower than
  what the live file had handed out. [observed: `restore_sequence.py`, SQLite 3.46.1 and 3.55.0]

### BLOBs: limits and incremental I/O

- A string or BLOB is at most `SQLITE_MAX_LENGTH` bytes, by default
  1,000,000,000; the implementation supports at most 2,147,483,645; the
  same limit bounds a whole row; `sqlite3_limit(SQLITE_LIMIT_LENGTH)` lowers
  it at run time, and the page recommends lowering it in security-sensitive
  applications. [source: sqlite-limits]
- Both builds have `MAX_LENGTH=1000000000`; `zeroblob(1000000001)`
  raised `DataError: string or blob too big`, as did a 6 MB value under a
  limit lowered to 5 MB with `Connection.setlimit`. [observed: `blobs.py, env.py`, SQLite 3.46.1 and 3.55.0]
- `sqlite3_blob_open` reads and writes one BLOB in place without loading it
  whole; it cannot change the BLOB's size (create it with `zeroblob`), fails
  on a WITHOUT ROWID table, and a handle whose row is updated or deleted
  expires and then fails with `SQLITE_ABORT`. [source: sqlite-blobopen]
  Python exposes it as `Connection.blobopen(table, column, rowid, *,
  readonly=False)` returning a file-like `Blob`. [source: py-sqlite3]
- Writing 3 MB in 64 KiB pieces through `blobopen` read back equal; writing
  past the end raised `ValueError`; a read after an `UPDATE` of the row
  raised "query aborted"; WITHOUT ROWID raised "cannot open table without
  rowid". [observed: `blobs.py`, SQLite 3.46.1 and 3.55.0]

### Pictures in the database at scale

- Published BLOB measurements, and measurements of when pictures in the
  database become slow against files beside it, are in [when pictures in an
  SQLite database become slow](sqlite-pictures-at-scale.md).

### What one copy covers

- The backup API, `VACUUM INTO` and `sqlite3_rsync` copy one database (and
  the backup API one schema, `main` by default). [source:
  sqlite-backup-api] [source: sqlite-vacuum] [source: sqlite-rsync]
- BLOBs stored in the database are pages of it, so any of these copies takes
  them in the same snapshot as the rows that point at them; files kept
  beside the database are outside every database transaction, and no SQLite
  page read describes copying them consistently with the database. This is
  an inference from the claims above, not a documented statement.
- A database transaction across several attached databases in WAL mode is
  atomic for each database, but "not atomic across all databases as a set".
  [source: sqlite-wal] (§1)

## Where this project departs from the subject

A backup is one step of the backup API, as decision
[0014](../../decisions/0014-backups-and-restores.md) chose. The copy is then
switched to a rollback journal, so it is not quite bit for bit
([Storage](../storage.md), Backups). Restoring is not built yet.

## Not covered

- How long a backup takes on the deployment's disk (measurements on one
  machine are on the [pictures page](sqlite-pictures-at-scale.md)), and
  whether pictures at phone-camera sizes would keep a step-wise backup from
  finishing between two commits.
- Whether Debian's 3.46.1-7+deb13u2 carries the WAL-reset fix (above).
- Why the same writer commits about half as fast in the uv image, both at
  `synchronous` FULL; no run isolated compiler, compile options or Python
  build.
- Litestream was not run, and its directory replication was not read.
- `sqlite3_rsync` was not run: 3.46.1 predates it, and neither image has the
  program.
- The CLI's `.backup` was read in trunk source, not run, and not read at
  3.46.1 or 3.55.0.
