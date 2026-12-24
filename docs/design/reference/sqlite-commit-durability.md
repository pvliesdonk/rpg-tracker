---
type: Reference
title: Which SQLite commits survive a power loss in WAL mode
description: What PRAGMA synchronous NORMAL and FULL sync in WAL mode and when, and why a FULL commit makes every earlier NORMAL commit durable, also one of another connection and one before a checkpoint.
subject_version: "SQLite 3.55.0 (its source, and Python 3.15.3's sqlite3 as uv 0.14.0 installs it) on Linux 7.2, ext4"
valid_for: "SQLite 3.x with a write-ahead log, on a system whose fsync reaches the disk"
generated:
  by: process:researching-references
  at: 2026-12-23T23:03:00+01:00
stale_after: 2027-12-23T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-23T23:15:00+01:00
status: stable
sources:
  - id: sqlite-pragma
    title: SQLite, "Pragma statements", PRAGMA synchronous
    resource: https://www.sqlite.org/pragma.html#pragma_synchronous
    accessed: 2026-12-23
  - id: sqlite-wal
    title: SQLite, "Write-Ahead Logging" (performance considerations)
    resource: https://www.sqlite.org/wal.html
    accessed: 2026-12-23
  - id: sqlite-fileformat
    title: SQLite, "Database File Format" (§4.1, WAL File Format)
    resource: https://www.sqlite.org/fileformat2.html#walformat
    accessed: 2026-12-23
  - id: sqlite-wal-c
    title: SQLite 3.55.0, src/wal.c, with the two macros of src/wal.h
    resource: https://github.com/sqlite/sqlite/blob/version-3.55.0/src/wal.c
    accessed: 2026-12-23
  - id: sqlite-pager-c
    title: SQLite 3.55.0, src/pager.c (sqlite3PagerSetFlags)
    resource: https://github.com/sqlite/sqlite/blob/version-3.55.0/src/pager.c
    accessed: 2026-12-23
  - id: sqlite-os-unix-c
    title: SQLite 3.55.0, src/os_unix.c (unixSync)
    resource: https://github.com/sqlite/sqlite/blob/version-3.55.0/src/os_unix.c
    accessed: 2026-12-23
  - id: man-fsync
    title: Linux man-pages, fsync(2)
    resource: https://man7.org/linux/man-pages/man2/fsync.2.html
    accessed: 2026-12-23
---

# Which SQLite commits survive a power loss in WAL mode

The server commits at `synchronous = NORMAL`, so a power loss may undo its
last commits. It notes at a clean stop that none was undone, with one commit
at `FULL`. That note is only true if it cannot be on the disk without every
commit before it. This page records why that holds.

## Scope

- Covers: what `NORMAL` and `FULL` sync at a commit, a checkpoint and a close
  in WAL mode; what a commit at `FULL` does for earlier ones; what SQLite
  keeps of a log that is damaged.
- Does not cover: rollback journals, `synchronous = OFF` and `EXTRA`, macOS
  and Windows, how fast each setting is
  ([sqlite-pictures-at-scale.md](sqlite-pictures-at-scale.md)), and the order
  of change numbers ([database-commit-order.md](database-commit-order.md)).
- Depended on by: `src/whatshisname/storage/generation.py`,
  `src/whatshisname/storage/engines.py` (`open_for_the_disk`), and
  [`docs/design/storage.md`](../storage.md), The generation.

## Claims

### What is documented

- At `NORMAL` in WAL mode a commit "might roll back following a power loss or
  system crash", and the database stays consistent. A crash of the
  application undoes no commit, whatever the setting. [source: sqlite-pragma]
- `FULL` in WAL mode is "atomic, consistent, isolated, and durable". [source:
  sqlite-pragma]
- Writers sync the log at every commit when `synchronous` is `FULL`, and omit
  that sync when it is `NORMAL`; the checkpoint is then "the only operation to
  issue an I/O barrier or sync operation". [source: sqlite-wal]
- Neither page says what a `FULL` commit does for earlier `NORMAL` ones. The
  rest of this page answers that.

### A commit at FULL syncs the whole log

- The setting belongs to the connection, and the log is one file for all of
  them. `sqlite3PagerSetFlags` gives a connection at `NORMAL` the flag to sync
  at a checkpoint, and one at `FULL` also the flag to sync at a commit.
  [source: sqlite-pager-c]
- At a commit with that flag, `walFrames` writes its frames after those that
  are there, then syncs the log file, and only then makes the commit visible
  in the log's index. [source: sqlite-wal-c]
- `fsync` flushes all changed data of the file its descriptor refers to, not
  only what was written through that descriptor. [source: man-fsync]
- So the sync takes along the frames other connections wrote at `NORMAL`.
  Seen: two commits at `NORMAL` made no sync; one at `FULL` on a second
  connection wrote its frames behind theirs in `n.db-wal` and called `fsync`
  on that file. [observed: `order.py` below under `strace -y -e
  trace=pwrite64,fsync,ftruncate,unlink`]
- The first sync of a log through a connection also syncs its folder, so that
  the name of a new log is on the disk. [source: sqlite-os-unix-c]
  [observed: `order.py`]

### A later commit does not count without the earlier ones

- A frame of the log is valid only when its checksum, computed over the log's
  header and all frames up to and including itself, matches. [source:
  sqlite-fileformat]
- So even where the disk kept a later commit and lost part of an earlier one,
  SQLite keeps neither. In a log with four commits, the last of them at
  `FULL`, one changed byte in any frame undid the commit that frame belonged
  to and every later one, and none before it. [observed: `damage.py` below, on
  each of the log's 9 frames]

### Across a checkpoint

- A checkpoint moves the log's pages into the database file, after which the
  log may start again from its beginning with a new salt. The checksums no
  longer reach back over what was there. What holds then is the order of the
  syncs: the log is synced, the pages are written, and once all of the log has
  been moved the database file is synced; only after that can the log start
  again. A connection at `NORMAL` does all of this. [source:
  sqlite-wal-c] (`walCheckpoint`, `walRestartLog`)
- Seen in that order, for a checkpoint on a connection at `NORMAL` followed by
  a commit at `NORMAL`, which wrote and synced a new header first, and one at
  `FULL`. [observed: `checkpoint.py` below under `strace`]
- Closing the last connection makes such a checkpoint, and deletes the log
  only when that succeeded, its syncs included. [source: sqlite-wal-c]
  (`sqlite3WalClose`) [observed: `order.py`]

### The server's own calls

- A start and a stop with Ctrl+C of the developer's server on a new folder:
  the marker's frame and an `fsync` of the log came before the port was bound;
  the first user's commit, at `NORMAL`, made no sync; at the stop came the
  marker's frame, an `fsync` of the log, and then the checkpoint of the close.
  [observed: `scripts/developer_server.py` under `strace -f`, uvicorn
  0.58.0]
- The engine that writes the marker reads back `synchronous` 2, `FULL`.
  [pins: tests/storage/test_engines.py::test_an_engine_for_one_purpose_is_the_writer_but_for_one_setting]

<details><summary><code>order.py</code>, <code>damage.py</code> and <code>checkpoint.py</code></summary>

```python
# order.py
import sqlite3, sys, os, shutil

path = sys.argv[1]


def say(t):
    os.write(2, f"## {t}\n".encode())


def conn(sync):
    c = sqlite3.connect(path, isolation_level=None)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute(f"PRAGMA synchronous={sync}")
    return c


a = conn("NORMAL")
a.execute("CREATE TABLE t(x, y)")
say("two NORMAL commits, first connection")
a.execute("INSERT INTO t VALUES(1, zeroblob(9000))")
a.execute("INSERT INTO t VALUES(2, '')")
say("one FULL commit, second connection")
b = conn("FULL")
b.execute("CREATE TABLE marker(v)")
say("after it")
for s in ("", "-wal"):
    shutil.copy(path + s, path + ".copy" + s)
say("one connection closes")
a.close()
say("the last one closes")
b.close()
say("end")
```

```python
# damage.py
import sqlite3, sys, struct, shutil, os

src = sys.argv[1]
wal = open(src + "-wal", "rb").read()
size = 4096 + 24
commits = [
    i
    for i in range((len(wal) - 32) // size)
    if struct.unpack(">I", wal[32 + i * size + 4 : 32 + i * size + 8])[0]
]
print("frames", (len(wal) - 32) // size, "commit frames", commits)


def state(w):
    shutil.copy(src, src + ".x")
    open(src + ".x-wal", "wb").write(w)
    c = sqlite3.connect(src + ".x")
    t = [r[0] for r in c.execute("select name from sqlite_schema")]
    r = (t, [r[0] for r in c.execute("select x from t")] if "t" in t else None)
    c.close()
    for s in ("", "-wal", "-shm"):
        if os.path.exists(src + ".x" + s):
            os.unlink(src + ".x" + s)
    return r


print("whole", state(wal))
for f in range((len(wal) - 32) // size):
    w = bytearray(wal)
    w[32 + f * size + 24 + 100] ^= 1
    print("damaged frame", f, state(bytes(w)))
```

```python
# checkpoint.py
import sqlite3, sys, os

path = sys.argv[1]


def say(t):
    os.write(2, f"## {t}\n".encode())


def conn(sync):
    c = sqlite3.connect(path, isolation_level=None)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute(f"PRAGMA synchronous={sync}")
    return c


a = conn("NORMAL")
a.execute("CREATE TABLE t(x)")
b = conn("FULL")
b.execute("SELECT * FROM t").fetchall()
say("a NORMAL commit")
a.execute("INSERT INTO t VALUES(1)")
say("a checkpoint on the NORMAL connection")
print(a.execute("PRAGMA wal_checkpoint").fetchone())
say("the next NORMAL commit, which starts the log again")
a.execute("INSERT INTO t VALUES(2)")
say("a FULL commit")
b.execute("INSERT INTO t VALUES(3)")
say("end")
os.write(2, b"")
os._exit(0)
```

</details>

## Where this project departs from the subject

It does not: it uses both settings as documented, on different connections
([storage.md](../storage.md), Opening the database and The generation).

## Not covered

- A real power loss. No power was cut and no disk or file system was made to
  drop writes; the claims rest on SQLite's source, the calls it made, and logs
  damaged by hand. A virtual machine that is reset, or a device-mapper target
  that drops writes, would test it.
- A disk or a virtual disk that reports a write as done before it is. No
  setting of SQLite helps there.
