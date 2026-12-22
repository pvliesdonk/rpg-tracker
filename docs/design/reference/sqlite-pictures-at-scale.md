---
type: Reference
title: "When pictures in an SQLite database become slow: measurements against files beside it"
description: What sqlite.org says about large databases, large BLOBs, overflow pages, page size, VACUUM's space and attached databases; published read measurements of BLOBs against files; and measurements of a notebook database holding 10 to 5,000 phone pictures (2 to 5 MB plus 200 KB and 30 KB copies) against the same pictures as files, with where backup, VACUUM INTO, integrity_check, VACUUM and a folder copy pass 1, 10 and 60 seconds, read latency, small-write waits and WAL growth.
subject_version: "SQLite 3.46.1 (Debian 3.46.1-7+deb13u2) in python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d (Python 3.15.3), and, for small writes during a copy and reads by id, SQLite 3.55.0 in uv's managed CPython 3.15.3 in ghcr.io/astral-sh/uv:0.13.17-trixie-slim@sha256:9de07888e993e24d9f47cae57e3c292e8abdc4f03821a64a30b24d6a964e6950, on SATA SSDs; host contrast SQLite 3.53.1 with Python 3.15.2 on tmpfs; sqlite.org documentation of 22 December 2026 (release 3.55.0)"
valid_for: "SQLite 3.x, measured on 3.46.1 and 3.55.0; the measurements for SATA-SSD storage like the one measured"
generated:
  by: process:researching-references
  at: 2026-12-22T08:57:19+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:57:40+01:00
status: stable
sources:
  - id: sqlite-whentouse
    title: SQLite, "Appropriate Uses For SQLite" (§2 Very large datasets, High Concurrency; §3 checklist)
    resource: https://www.sqlite.org/whentouse.html
    accessed: 2026-12-22
  - id: sqlite-blobs
    title: SQLite, "Internal Versus External BLOBs in SQLite"
    resource: https://www.sqlite.org/intern-v-extern-blob.html
    accessed: 2026-12-22
  - id: sqlite-fasterthanfs
    title: SQLite, "35% Faster Than The Filesystem"
    resource: https://www.sqlite.org/fasterthanfs.html
    accessed: 2026-12-22
  - id: sqlite-fileformat
    title: SQLite, "Database File Format" (§1.6 payload and overflow thresholds, §1.7 overflow pages)
    resource: https://www.sqlite.org/fileformat2.html
    accessed: 2026-12-22
  - id: sqlite-pragma
    title: SQLite, "Pragma statements" (page_size, synchronous)
    resource: https://www.sqlite.org/pragma.html
    accessed: 2026-12-22
  - id: sqlite-limits
    title: SQLite, "Limits In SQLite" (Maximum Number Of Attached Databases)
    resource: https://www.sqlite.org/limits.html
    accessed: 2026-12-22
  - id: sqlite-vacuum
    title: SQLite, "VACUUM" (§3 How VACUUM works)
    resource: https://www.sqlite.org/lang_vacuum.html
    accessed: 2026-12-22
  - id: sqlite-tempfiles
    title: SQLite, "Temporary Files Used By SQLite" (§2.9 Transient Database Used By VACUUM)
    resource: https://www.sqlite.org/tempfiles.html
    accessed: 2026-12-22
  - id: sqlite-attach
    title: SQLite, "ATTACH DATABASE"
    resource: https://www.sqlite.org/lang_attach.html
    accessed: 2026-12-22
  - id: sqlite-wal
    title: SQLite, "Write-Ahead Logging" (§6 Avoiding Excessively Large WAL Files)
    resource: https://www.sqlite.org/wal.html
    accessed: 2026-12-22
---

# When pictures in an SQLite database become slow: measurements against files beside it

The domain model (section 10) leaves open whether a picture sits in the
database or in a file beside it, and decision
[0007](../../decisions/0007-sqlite.md) keeps the notebook's data in one SQLite
file. This page records what sqlite.org says about large databases and large
BLOBs, and what was measured as a database of phone pictures grew, against
the same pictures as files beside it. It records the world, not the
notebook's choice. How a live database is copied and restored, and BLOB
limits and incremental BLOB I/O, are in [copying, restoring and checking an
SQLite database while the server runs](sqlite-backup-and-blobs.md).

## Scope

- Covers: sqlite.org's guidance on size, overflow pages, page size, VACUUM's
  temporary space and attached databases; its published BLOB measurements;
  measurements at 10 to 5,000 pictures of backup, `VACUUM INTO`, a folder
  copy, `quick_check`, `integrity_check`, `VACUUM`, opening, reads by id,
  inserts, small writes waiting on a picture insert or on a copy, WAL growth
  and checkpoints, and small columns stored beside a BLOB; what `synchronous`
  NORMAL gives up in WAL mode; small writes during a copy and reads by id
  repeated on SQLite 3.55.0.
- Does not cover: how to copy or restore safely (the page above), image
  formats and resizing, network transfer to phones.
- Depended on by: no code yet. Informs research issue #390 and the Pictures
  feature.
- The scripts are in the working notes on issue #390, not in this repository.

## Claims

### Published measurements

- sqlite.org's 2011 measurement (SQLite 3.7.8, ext4, 100 MB of BLOBs, read
  in random order, the database storing the file name for external BLOBs)
  concludes that below about 100 KB reads are faster from the database and
  above it from separate files, and that 8,192- or 16,384-byte pages suit
  large BLOBs best. At 4,096-byte pages (the image's default) the ratio of
  file time to database time was 2.261 at 10 KB, 1.173 at 50 KB, 0.890 at
  100 KB and 0.487 at 1 MB, so the crossover there lies between 50 and 100
  KB. The page adds that "your mileage may vary". A 2017 update says 3.19.0 is about 35%
  faster than direct disk I/O for 10 KB BLOBs. [source: sqlite-blobs]
- "35% Faster Than The Filesystem" (2017) measured 100,000 BLOBs of about
  10 KB: reads and writes about 35% faster than one file each, and about 20%
  less disk space. All database reads ran in one database transaction; one
  per read made SQLite "much slower, and uncompetitive". The page warns
  some reviewers saw higher latency and that a cold cache favours files,
  and says the filesystem "will generally be faster for larger blobs".
  [source: sqlite-fasterthanfs] (§1, §2, §2.3)
- A rough run in the image (Python `SELECT` per BLOB against `open().read()`
  per file, warm cache, one run each, the container's own filesystem, not a
  benchmark) gave file/database time ratios of 0.90 at 10 KB, 0.54 at 100
  KB, 0.35 at 1 MB and 0.33 at 5 MB; 4,000 files of 10 KB took 49.2 MB on
  disk against a 41.0 MB database. Each `SELECT` ran in its own implicit
  database transaction, the case sqlite.org calls uncompetitive, so this
  does not refute its measurements. [observed: `blobs.py` in python:3.15-slim, Python 3.15.1 with SQLite 3.46.1, 21 December 2026]


### What sqlite.org says about large databases and large BLOBs

- SQLite's own guidance: "For device-local storage with low writer
  concurrency and less than a terabyte of content, SQLite is almost always a
  better solution"; when content "might creep into the terabyte range", a
  client/server database is worth considering. The size limit is 281 TB.
  [source: sqlite-whentouse] (§2 Very large datasets, §3)
- With one writer at a time, "no lock lasts for more than a few dozen
  milliseconds" in the usual case, and "a write transaction only takes
  milliseconds". [source: sqlite-whentouse] (§2 High Concurrency, §3)
- A row whose payload does not fit its b-tree leaf page keeps at most U-35
  bytes there (4,061 at 4,096-byte pages) and spills the rest onto overflow
  pages that "form a linked list". The thresholds are meant to keep the
  record header on the b-tree page. [source: sqlite-fileformat] (§1.6
  payload computation, §1.7) So reading a column stored after a large BLOB
  in the same row means walking that chain. That is an inference; the
  observation below bears it out.
- The default page size of 4,096 "is recommended for most applications",
  and a new page size takes effect only on a new database or on a VACUUM
  outside WAL mode. [source: sqlite-pragma] (page_size) The 2011 BLOB
  matrix found 8,192 or 16,384 best for large BLOBs. [source: sqlite-blobs]
- VACUUM builds the database again in a temporary file "no larger than the
  original database", then copies it back through the rollback journal or
  WAL. [source: sqlite-tempfiles] (§2.9) [source: sqlite-vacuum] (§3)
- In WAL mode, `synchronous` NORMAL "is safe from corruption", but "A
  transaction committed in WAL mode with synchronous=NORMAL might roll back
  following a power loss or system crash". "Transactions are durable across
  application crashes regardless of the synchronous setting or journal
  mode." FULL in WAL mode is ACID. [source: sqlite-pragma] (synchronous)
- Pictures in an attached database: in WAL mode a database transaction
  across attached files is atomic only per file, and "if the host computer
  crashes in the middle of a COMMIT where two or more database files are
  updated, some of those files might get the changes where others might
  not". [source: sqlite-attach] A connection attaches at most 10 databases
  by default (125 at most). [source: sqlite-limits]

### How the measurements were made

- Setup:
  - The image is `python:3.15-slim` pinned by the Dockerfile's digest
    (`sha256:b70a7fb3…e41d`, Python 3.15.3, SQLite 3.46.1, Debian 13.8). The
    machine's local `python:3.15-slim` tag was stale (Python 3.15.1,
    Debian 13.7, built 21 October 2026); the rough run under Published
    measurements and the observations on the backup page ran on that tag,
    with the same SQLite 3.46.1.
  - Storage: a Docker volume on ext4, on an LVM thin pool over two SATA
    SSDs (Samsung 870 EVO). The host has 16 cores and 125 GB of RAM, about
    23 GB of it free.
  - The database is in WAL mode with `synchronous` FULL, 4,096-byte pages,
    automatic checkpoints at 1,000 pages and the default cache.
  - A picture is an original of 2 to 5 MB (uniformly random, incompressible)
    plus copies of 200 KB and 30 KB. The three are rows of a table of their
    own, keyed by `INTEGER PRIMARY KEY`, written in one database
    transaction per picture, beside 20,000 small rows.
  - The files variant writes the same bytes as one file each, with an fsync
    per file, plus a small database.
  - "Cold" means `posix_fadvise(DONTNEED)` on the file before each read.
  - One run per scale, medians of 5 or 20 samples. The host was busy
    during the runs (swap full, other containers running), and the source's
    cache state was not controlled for the backup and `VACUUM INTO`.
  - 20,000 pictures was not run: about an hour and about 225 GB of disk at
    the peak.

  [observed: `bench_pictures.py` in python:3.15-slim pinned by digest (Python 3.15.3, SQLite 3.46.1), 22 December 2026]

### As the database grows

| Pictures (database size) | 100 (0.39 GB) | 1,000 (3.76 GB) | 5,000 (18.7 GB) |
|---|---|---|---|
| One-step backup, then `sync` | 2.9 s | 18.3 s | 107 s |
| `VACUUM INTO` | 2.0 s | 13.2 s | 107 s |
| Files: copy the folder, `sync`, back up the small database | 2.4 s | 22.2 s | 115 s |
| `quick_check` / `integrity_check` | 1.1 / 1.1 s | 9.8 / 10.5 s | 51 / 48 s |
| `VACUUM` in place (WAL mode) | 3.6 s | 37 s | 347 s |
| WAL file that VACUUM left | 0.48 GB | 3.86 GB | 18.9 GB |
| Open, then read one small row (cold) | 0.6 ms | 0.9 ms | 0.7 ms |
| One small row by id, open connection, OS cache evicted (median / max) | 0.01 / 0.6 ms | 0.07 / 0.7 ms | 0.13 / 0.7 ms |
| Original by id, cold / warm: database | 12.6 / 1.2 ms | 11.1 / 0.9 ms | 12.4 / 0.8 ms |
| Original by id, cold / warm: file | 8.0 / 0.8 ms | 7.4 / 0.5 ms | 7.8 / 0.6 ms |
| 30 KB copy by id, cold / warm: database | 1.0 / 0.02 ms | 1.0 / 0.01 ms | 1.0 / 0.01 ms |
| 30 KB copy by id, cold / warm: file | 0.2 / 0.01 ms | 0.2 / 0.01 ms | 0.2 / 0.01 ms |
| Insert one picture, median (max): database | 52 ms (0.10 s) | 49 ms (1.06 s) | 47 ms (0.92 s) |
| Insert one picture, median (max): files | 32 ms (0.10 s) | 31 ms (0.21 s) | 28 ms (1.15 s) |
| Small write while a 5 MB picture insert holds the lock (median / max) | 70 / 95 ms | 65 / 70 ms | 65 / 82 ms |

- With nothing else running, one small write took 3.7 ms (max 7.8 ms) with
  `synchronous` FULL and 0.09 ms with NORMAL, over 50 runs.
  [observed: `small_write_baseline.py` in python:3.15-slim pinned by digest (Python 3.15.3, SQLite 3.46.1), 22 December 2026]
- What the table shows (an inference from it):
  - Reads by id did not slow as the database grew. The small table stayed at
    20,000 rows throughout, so its reads could not slow down. An open,
    and a 30 KB or 2 to 5 MB picture stayed flat from 0.39 to 18.7 GB, both
    cold and warm. Pictures read from the database took longer than the same
    bytes read from files: about 12 against 8 ms cold for an original, and
    1.0 against 0.2 ms for a 30 KB copy.
  - A small write waited for a picture insert holding the write lock about
    as long as that insert took, 65 to 70 ms, at every scale.
  - Operations over the whole database grew with its size, and copying the
    folder grew the same way. Backup, `VACUUM INTO` and the folder copy
    moved about 160 to 175 MB a second at 5,000 pictures.
  - `VACUUM` in place took about three times as long as `VACUUM INTO` at
    1,000 and 5,000 pictures. Its
    temporary file plus a WAL as large as the database needed about twice
    the database's size in free space.
  - Automatic checkpoints held the WAL at 9.2 MB or less while pictures
    were inserted, at every scale. With them off, 20 pictures grew it to 76
    to 80 MB, and one `wal_checkpoint(TRUNCATE)` took 0.23 to 0.37 s,
    independent of the database's size.
  [observed: `bench_pictures.py` in python:3.15-slim pinned by digest (Python 3.15.3, SQLite 3.46.1), 22 December 2026]

### Small writes while a copy runs

- Small writes sampled over the whole of a copy, at 1,000 pictures (3.74 GB),
  one every 0.5 s, two runs each:
  - With nothing else running, writes took 9 to 11 ms (max 15 ms).
  - During a one-step backup they took a median of 39 to 856 ms and a
    maximum of 4.0 to 4.7 s.
  - During `VACUUM INTO`: a median of 34 to 99 ms, a maximum of 5.5 to
    6.1 s.
  - During a plain copy of a 3.7 GB file on the same filesystem, followed
    by `sync`: a median of 58 to 87 ms, a maximum of 2.9 to 6.3 s.
  - With the writing connection at `synchronous=NORMAL`, during a backup:
    a median of 0.1 ms and a maximum of 15 ms.
  - Inserting a 3.7 MB picture every second during a backup, three got in;
    the slowest waited 14.0 and 15.7 s.
  - In no case did a write wait for a lock; the copies only read the
    database. The first measurements above sampled only the first second of
    each copy (median 38 ms), which missed these stalls.

  [observed: `backup_contention.py` in python:3.15-slim pinned by digest (Python 3.15.3, SQLite 3.46.1), 22 December 2026]
- That a commit's fsync waits behind the copy's writes to the same
  filesystem is an inference. The stalls came with `synchronous` FULL and
  with a plain file copy, and vanished with NORMAL during a backup, which
  does not sync each commit in WAL mode; during `VACUUM INTO` some NORMAL
  writes still waited seconds (next section). The kernel's behaviour was not
  researched.
- During the backup, the WAL kept every picture inserted meanwhile (11.3 MB
  after three) and was checkpointed in full once the backup ended. That
  fits WAL §6: a checkpoint cannot reset the WAL while a reader holds an
  older snapshot. [source: sqlite-wal] (§6) [observed: `backup_contention.py` in python:3.15-slim pinned by digest (Python 3.15.3, SQLite 3.46.1), 22 December 2026]

### Small writes and reads by id on SQLite 3.55.0, against 3.46.1

- The same script ran in both images, one after the other, on a fresh Docker
  volume of the same disk: the database grown to 500 pictures (1.85 GB), then
  to 1,000 (3.76 GB), as in the setup above; a small write every 0.5 s
  sampled over the whole of each copy, the writing connection at
  `synchronous` FULL or NORMAL, the copy's own connection at the default
  (FULL in both builds); 20 reads by id, cold then warm. Each cell gives the
  median, then the maximum, over two runs. The builds differ in more than
  the SQLite version, so a difference between the columns is one of builds,
  not isolated to the version. [observed: `design_checks.py`, 500 and 1,000 pictures, two runs each, in python:3.15-slim pinned by digest (SQLite 3.46.1) and ghcr.io/astral-sh/uv:0.13.17-trixie-slim pinned by digest (uv's CPython 3.15.3, SQLite 3.55.0), 22 December 2026]

| Small write (median; max) | 500, 3.46.1 | 500, 3.55.0 | 1,000, 3.46.1 | 1,000, 3.55.0 |
|---|---|---|---|---|
| Nothing else running, FULL | 7.5–11 ms; 0.11 s | 8.1–11 ms; 16 ms | 13 ms; 16 ms | 8.8–12 ms; 13 ms |
| Nothing else running, NORMAL | 0.1–0.15 ms; 5 ms | 0.1 ms; 7 ms | 0.1 ms; 5 ms | 0.1 ms; 10 ms |
| During a one-step backup, FULL | 50–59 ms; 3.7 s | 46–59 ms; 3.6 s | 53–114 ms; 9.9 s | 45–46 ms; 7.3 s |
| During a one-step backup, NORMAL | 0.1–0.2 ms; 49 ms | 0.1 ms; 46 ms | 0.1 ms; 0.13 s | 0.1 ms; 0.14 s |
| During `VACUUM INTO`, FULL | 0.11–0.14 s; 5.4 s | 0.16–0.21 s; 6.1 s | 57–67 ms; 12.2 s | 96–136 ms; 13.2 s |
| During `VACUUM INTO`, NORMAL | 0.1 ms; 3.4 s | 0.1 ms; 80 ms | 0.1 ms; 6.7 s | 0.1 ms; 5.4 s |

- The copies took about 11 s at 500 pictures and 22 s at 1,000 in both
  images, and inserting one picture took a median of 47 to 51 ms.
- With NORMAL, writes during a backup never waited more than 0.14 s. During
  `VACUUM INTO` the median stayed at 0.1 ms, but single writes still waited
  3.4 to 6.7 s in five of the eight runs: one of four at 500 pictures, all
  four at 1,000. With FULL the longest waits grew with the copy, to 6 to 13 s
  at 1,000 pictures.
- Reads by id, cold / warm medians, 3.46.1 then 3.55.0: a small row 0.10 /
  0.01 and 0.07 / 0.00 ms at 500, 0.16 / 0.02 and 0.12 / 0.00 ms at 1,000;
  an original 13.1 / 2.7 and 13.5 / 1.3 ms at 500, 12.8 / 2.8 and
  13.2 / 1.4 ms at 1,000; a 30 KB copy 1.1 / 0.01 and 1.0 / 0.01 ms at 500,
  1.0 / 0.01 and 1.0 / 0.02 ms at 1,000. Only the warm original differed,
  about twice as fast on 3.55.0's build; the table above had it at 0.9 ms on
  3.46.1, on a differently loaded host.
- `secure_delete` was on in 3.46.1's build and off in 3.55.0's
  ([deleted content in a copy](sqlite-backup-and-blobs.md)); none of these
  measurements deletes a picture.

### Where each operation passes 1, 10 and 60 seconds

- Where each operation over the whole database passed 1, 10 and 60 seconds
  on this disk, by linear interpolation between the measured scales and by
  extrapolation beyond 5,000 (an estimate, not a measurement, assuming time
  stays linear in size at about 170 MB/s):
  - One-step backup: 0.86 s at 10 pictures and 1.1 s at 25, so 1 s at about
    20 (75 MB); 10 s at about 510
    pictures (1.9 GB); 60 s at about 2,900 (11 GB); about 440 s at 20,000.
  - `VACUUM INTO`: 0.93 s at 50 and 2.0 s at 100, so 1 s at about 55; 10 s
    at about 740 (2.8 GB); 60 s at about
    3,000 (11 GB); about 460 s at 20,000.
  - Folder copy (files variant): 1.0 s at 50; 10 s at about 450; 60 s at
    about 2,600; about 460 s at 20,000.
  - `integrity_check`: 0.58 s at 50 and 1.1 s at 100, so 1 s at about 90;
    10 s at about 950; 60 s at about
    6,300 (extrapolated); about 190 s at 20,000.
  - `VACUUM` in place: 0.91 s at 25 and 2.1 s at 50, so 1 s at about 27;
    10 s at about 270; 60 s at about
    1,300; about 1,500 s at 20,000, with about 150 GB free needed.
  - Opens and reads by id stayed far below 1 s at every scale. Inserting
    the 5,000 pictures one by one, the slowest took 1.06 s for the database
    (in the batch up to 1,000) and 1.15 s for files. Small writes passed 1 s
    only while a copy ran with `synchronous` FULL (above).
  [observed: `bench_pictures.py`, at 10, 25, 50, 100, 1,000 and 5,000 pictures, in python:3.15-slim pinned by digest (Python 3.15.3, SQLite 3.46.1), 22 December 2026]

### Small columns in the same row as a BLOB

- Small columns in the same row as a 3 MB BLOB, over 300 such rows
  (1.8 GB), cold / warm:
  - A column stored before the BLOB read in 0.36 / 0.045 ms per row; one
    stored after it, in 10.4 / 2.1 ms.
  - The same columns with the BLOB in a table of its own: 0.22 / 0.040 ms.
  - Reading all 300 rows took 26 ms cold for the column before the BLOB,
    3,461 ms for the column after it, and 4.6 ms with the BLOB in its own
    table.
  [observed: `blob_layout.py` in python:3.15-slim pinned by digest (Python 3.15.3, SQLite 3.46.1), 22 December 2026]

### Host contrast

- On the host's Python 3.15.2 with SQLite 3.53.1 the same benchmark ran at
  100 pictures in a tmpfs (RAM) directory. Backup took 1.3 s,
  `VACUUM INTO` 0.29 s, `integrity_check` 0.08 s and `VACUUM` 1.0 s. A
  small write waited 18 ms behind a 12 ms picture insert, and an original
  read in 1.6 ms from the database against 0.6 ms from a file, cold or warm
  alike. Both the storage and the SQLite release differ from the run in
  the image, so the contrast does not separate them.
  [observed: `bench_pictures.py` on the host, Python 3.15.2 with SQLite
  3.53.1, on tmpfs, 22 December 2026]


## Where this project departs from the subject

Nothing is built yet.

## Not covered

- Why a commit's fsync stalls behind a large copy (ext4's journal and
  writeback were not researched), and whether copying a folder of picture
  files stalls commits as copying one 3.7 GB file did: the folder copy was
  sampled only for its first second.
- The thresholds hold for this machine's SATA SSDs; a different disk, a
  smaller page cache, or 20,000 pictures (extrapolated, not run) change them.
  Page sizes other than 4,096, `synchronous` NORMAL beyond small writes
  during a copy, memory-mapped I/O and an attached picture database were not
  measured. Only small writes and reads by id were repeated on SQLite 3.55.0;
  the other figures are 3.46.1's.
- Why a small write at `synchronous` NORMAL, which does not sync, still
  waited seconds during `VACUUM INTO` but not during a backup.
