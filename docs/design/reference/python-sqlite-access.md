---
type: Reference
title: "How a FastAPI server in Python talks to SQLite: sqlite3, SQLAlchemy, SQLModel, aiosqlite"
description: How Python 3.15's sqlite3, SQLAlchemy 2.1 (Core and ORM), SQLModel and aiosqlite open, share, pool and configure SQLite connections, control database transactions (autocommit, BEGIN IMMEDIATE), set per-connection pragmas and report SQLITE_BUSY; and what FastAPI's documentation recommends and how it runs sync routes and dependencies in threads.
subject_version: "Python 3.15.3 with SQLite 3.46.1 (the pinned python:3.15-slim image) and with SQLite 3.55.0 (uv's managed Python in ghcr.io/astral-sh/uv:0.13.17-trixie-slim), Python 3.15.2 with SQLite 3.53.1 for contrast; SQLAlchemy 2.1.10; SQLModel 0.0.51; aiosqlite 0.22.1; FastAPI 0.168.4 (Starlette 1.11.2, AnyIO 4.16.0); documentation of 21 December 2026"
valid_for: "Python 3.15 (python:3.15-slim, or uv's managed Python 3.15); SQLAlchemy 2.1.x; SQLModel 0.0.x; aiosqlite 0.22.x; FastAPI 0.168.x; SQLite 3.x"
generated:
  by: process:researching-references
  at: 2026-12-22T08:15:00+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:30:00+01:00
status: stable
sources:
  - id: py-sqlite3
    title: Python 3.15 documentation, sqlite3 (connect, threadsafety, Connection.autocommit, transaction control, exceptions)
    resource: https://docs.python.org/3.15/library/sqlite3.html
    accessed: 2026-12-21
  - id: py-sqlite3-316
    title: Python 3.16 (in development) documentation, sqlite3
    resource: https://docs.python.org/3.16/library/sqlite3.html
    accessed: 2026-12-21
  - id: py-whatsnew-316
    title: What's New In Python 3.16, sqlite3 section
    resource: https://docs.python.org/3.16/whatsnew/3.16.html
    accessed: 2026-12-21
  - id: sa-sqlite
    title: SQLAlchemy 2.1.10 documentation, SQLite dialect (transactions with the sqlite3 driver, foreign key support, pysqlite pooling, aiosqlite)
    resource: https://docs.sqlalchemy.org/en/21/dialects/sqlite.html
    accessed: 2026-12-21
  - id: sa-sqlite-20
    title: SQLAlchemy 2.0.59 documentation, SQLite dialect
    resource: https://docs.sqlalchemy.org/en/20/dialects/sqlite.html
    accessed: 2026-12-21
  - id: sa-events
    title: SQLAlchemy 2.1 documentation, Core Events (PoolEvents.connect, ConnectionEvents.begin)
    resource: https://docs.sqlalchemy.org/en/21/core/events.html
    accessed: 2026-12-21
  - id: sa-exc
    title: SQLAlchemy 2.1 documentation, Core Exceptions (DBAPIError, OperationalError)
    resource: https://docs.sqlalchemy.org/en/21/core/exceptions.html
    accessed: 2026-12-21
  - id: sa-create-src
    title: SQLAlchemy 2.1.10 source, engine/create.py (create_engine's hide_parameters; read in .venv)
    resource: https://github.com/sqlalchemy/sqlalchemy/blob/rel_2_1_10/lib/sqlalchemy/engine/create.py
    accessed: 2026-12-23
  - id: sa-exc-src
    title: SQLAlchemy 2.1.10 source, exc.py (StatementError; read in .venv)
    resource: https://github.com/sqlalchemy/sqlalchemy/blob/rel_2_1_10/lib/sqlalchemy/exc.py
    accessed: 2026-12-23
  - id: sa-errors
    title: SQLAlchemy 2.1 documentation, Error Messages ("QueuePool limit of size <x> overflow <y> reached")
    resource: https://docs.sqlalchemy.org/en/21/errors.html
    accessed: 2026-12-21
  - id: sa-session-basics
    title: SQLAlchemy 2.1 documentation, Session Basics ("Is the Session thread-safe?")
    resource: https://docs.sqlalchemy.org/en/21/orm/session_basics.html
    accessed: 2026-12-21
  - id: sa-asyncio
    title: SQLAlchemy 2.1 documentation, Asynchronous I/O (asyncio)
    resource: https://docs.sqlalchemy.org/en/21/orm/extensions/asyncio.html
    accessed: 2026-12-21
  - id: fa-sql
    title: FastAPI documentation, SQL (Relational) Databases
    resource: https://fastapi.tiangolo.com/tutorial/sql-databases/
    accessed: 2026-12-21
  - id: fa-async
    title: FastAPI documentation, Concurrency and async / await
    resource: https://fastapi.tiangolo.com/async/
    accessed: 2026-12-21
  - id: fa-deps-yield
    title: FastAPI documentation, Dependencies with yield
    resource: https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/
    accessed: 2026-12-21
  - id: fa-concurrency
    title: FastAPI 0.168.4 source, fastapi/concurrency.py (contextmanager_in_threadpool)
    resource: https://raw.githubusercontent.com/fastapi/fastapi/0.168.4/fastapi/concurrency.py
    accessed: 2026-12-21
  - id: anyio-threads
    title: AnyIO documentation (stable), Working with threads
    resource: https://anyio.readthedocs.io/en/stable/threads.html
    accessed: 2026-12-21
  - id: aiosqlite-docs
    title: aiosqlite documentation (stable), front page and API reference
    resource: https://aiosqlite.omnilib.dev/en/stable/
    accessed: 2026-12-21
  - id: sqlmodel-notes
    title: SQLModel documentation, Release Notes
    resource: https://sqlmodel.tiangolo.com/release-notes/
    accessed: 2026-12-21
  - id: pypi
    title: PyPI JSON API for sqlalchemy, sqlmodel, aiosqlite, fastapi, greenlet
    resource: https://pypi.org/pypi/sqlalchemy/json
    accessed: 2026-12-21
  - id: sqlite-pragma
    title: SQLite, "Pragma statements" (foreign_keys, journal_mode, busy_timeout; query_only on 2026-12-23)
    resource: https://www.sqlite.org/pragma.html
    accessed: 2026-12-21
  - id: sqlite-wal
    title: SQLite, "Write-Ahead Logging" (§1 Overview, §2.2 Concurrency, §3 Activating And Configuring WAL Mode)
    resource: https://www.sqlite.org/wal.html
    accessed: 2026-12-23
  - id: sqlite-fk
    title: SQLite, "SQLite Foreign Key Support" (§2 Enabling Foreign Key Support)
    resource: https://www.sqlite.org/foreignkeys.html
    accessed: 2026-12-21
  - id: sqlite-rescode
    title: SQLite, "Result and Error Codes" (SQLITE_BUSY, SQLITE_BUSY_SNAPSHOT)
    resource: https://www.sqlite.org/rescode.html
    accessed: 2026-12-21
  - id: sqlite-busy-timeout
    title: SQLite C interface, sqlite3_busy_timeout()
    resource: https://www.sqlite.org/c3ref/busy_timeout.html
    accessed: 2026-12-21
---

# How a FastAPI server in Python talks to SQLite: sqlite3, SQLAlchemy, SQLModel, aiosqlite

Decision 0007 put the notebook's data in one SQLite file with the server
process as its only writer, and decision 0006 asks that every write be one
database transaction that also records a numbered change. Between the route
and the file sits a Python layer: the standard library's `sqlite3`, or
SQLAlchemy on top of it, or SQLModel on top of that, sync or async. This page
records how each layer opens and shares connections, begins and ends database
transactions, applies per-connection settings and reports a busy database,
and what FastAPI's own documentation recommends. What SQLite itself
guarantees about one writer and commit order is in
[commit order and sequence numbers](database-commit-order.md); this page
does not repeat it.

Observations ran in the image the Dockerfile pins (`python:3.15-slim`
at digest `b70a7fb3…`: Python 3.15.3, SQLite 3.46.1, not a free-threaded
build), and were run again on 22 December 2026 under uv's managed Python
3.15.3 with SQLite 3.55.0 (`ghcr.io/astral-sh/uv:0.13.17-trixie-slim`, also
not free-threaded), the Python the image is to move to (#390). Every
observation gave the same result on both SQLite releases; the scripts named
in the markers are in the working notes on issue #390, not in the
repository.

## Scope

- Covers: `sqlite3` threads, `check_same_thread`, `threadsafety`,
  `autocommit` and the legacy mode, `timeout`; SQLAlchemy 2.1's pysqlite
  and aiosqlite dialects (database transactions, `BEGIN IMMEDIATE` through
  event hooks, pool classes, pragmas on connect, `SQLITE_BUSY`); SQLModel's
  relation to SQLAlchemy; aiosqlite; FastAPI's SQL tutorial, its threadpool
  and dependencies with `yield`.
- Does not cover: performance or throughput; migrations (Alembic); how SQLite
  enforces foreign keys, types values or searches text; backups; Python's
  free-threaded build beyond one warning; PostgreSQL.
- Depended on by: `src/whatshisname/api/reads.py`,
  `src/whatshisname/storage/engines.py`, `reading.py`, `changes.py` and
  `users.py` beside it, `src/whatshisname/api/oidc.py` (its login writes from
  a thread of the pool), and
  [`docs/design/storage.md`](../storage.md). Informed research issue #390 (how
  the notebook stores the domain model) and informs the write path of
  decisions 0006 and 0007.

## Claims

### Releases current on 21 December 2026

- SQLAlchemy 2.1.10 (4 December 2026, requires Python 3.11 or later), SQLModel
  0.0.51 (16 December 2026, requires `SQLAlchemy<2.2.0,>=2.0.14`), aiosqlite
  0.22.1 (23 December 2025), FastAPI 0.168.4 (21 December 2026), greenlet
  3.5.6. [source: pypi] SQLAlchemy's documentation calls 2.1.10 the "current
  release" and 2.0.59 the "legacy version". [source: sa-sqlite] [source:
  sa-sqlite-20]
- In SQLAlchemy 2.1, "greenlet is no longer installed by default; to use the
  asyncio extension, the sqlalchemy[asyncio] target must be used". [source:
  sa-asyncio]

### sqlite3: threads

- `sqlite3.threadsafety` is set from the threading mode SQLite was compiled
  with; level 3 ("serialized") means "Threads may share the module,
  connections and cursors". [source: py-sqlite3] (`threadsafety`)
- The image's `sqlite3` reports `threadsafety` 3 and SQLite's compile
  option `THREADSAFE=1`; the host's Python 3.15.2 with SQLite 3.53.1 reports
  the same. [observed: `env.py`; Python 3.15.3 with SQLite 3.46.1 and with
  3.55.0, Python 3.15.1 with 3.46.1, Python 3.15.2 with 3.53.1 on the host]
- `check_same_thread` defaults to `True`: "ProgrammingError will be raised
  if the database connection is used by a thread other than the one that
  created it. If False, the connection may be accessed in multiple threads;
  write operations may need to be serialized by the user to avoid data
  corruption." [source: py-sqlite3] (`connect`)
- In Python 3.15 "All parameters except database are now keyword-only" in
  `sqlite3.connect()`; passing `timeout` by position raises `TypeError`.
  [source: py-sqlite3] [observed: `env.py`; Python 3.15.3, SQLite 3.46.1 and 3.55.0]

### sqlite3: who begins a database transaction

- `Connection.autocommit` takes `False` (PEP 249 behaviour, "the
  recommended value"), `True` (SQLite's own autocommit mode) or
  `LEGACY_TRANSACTION_CONTROL`, "currently the default value"; "The default
  will change to False in a future Python release." [source: py-sqlite3]
  (`Connection.autocommit`, `connect`)
- The Python 3.16 development documentation says the same, with no release
  named, and What's New in Python 3.16 does not mention `autocommit`.
  [source: py-sqlite3-316] [source: py-whatsnew-316]
- SQLAlchemy's documentation names a release where Python's does not: the
  legacy default "will continue through Python 3.15 before being removed in
  Python 3.16", and elsewhere "(3.16 as of this writing)". [source: sa-sqlite]
  (Legacy Transaction Mode with the sqlite3 driver)
- With `autocommit=False`, "sqlite3 ensures that a transaction is always
  open", reopening one right after each `commit()` and `rollback()`, and
  "uses BEGIN DEFERRED statements when opening transactions". [source:
  py-sqlite3] (Transaction control via the autocommit attribute)
- Under the legacy mode with `isolation_level` not `None`, `sqlite3` opens
  a database transaction implicitly only before `INSERT`, `UPDATE`,
  `DELETE` or `REPLACE`; `isolation_level` picks `DEFERRED` (default),
  `IMMEDIATE` or `EXCLUSIVE`; `None` opens none and leaves control to
  explicit SQL. `isolation_level` has no effect unless `autocommit` is
  `LEGACY_TRANSACTION_CONTROL`. [source: py-sqlite3] (Transaction control via
  the isolation_level attribute)
- So the legacy mode with `isolation_level="IMMEDIATE"` sends a `SELECT`
  outside any database transaction and `BEGIN IMMEDIATE` only before the
  first write: the statements sent were `select`, `BEGIN IMMEDIATE`,
  `insert`, `COMMIT`. [observed: `stdlib_tx.py`, trace callback; Python
  3.15.3 with SQLite 3.46.1 and 3.55.0, Python 3.15.2 with SQLite 3.53.1]
- With `autocommit=False` a connection is already inside a database
  transaction when `connect()` returns (`in_transaction` is `True`), and
  executing `BEGIN IMMEDIATE` fails with `OperationalError: cannot start a
  transaction within a transaction`. No setting of `sqlite3` makes it open
  with `IMMEDIATE` in this mode: the documentation names only `BEGIN
  DEFERRED`. [observed: `stdlib_tx.py`; Python 3.15.3 with SQLite 3.46.1
  and 3.55.0, Python 3.15.2 with SQLite 3.53.1] [source: py-sqlite3]

### sqlite3: waiting on a lock

- `timeout` is "How many seconds the connection should wait before raising
  an OperationalError when a table is locked"; the default is five seconds.
  [source: py-sqlite3] (`connect`)
- `timeout` sets SQLite's busy timeout: `PRAGMA busy_timeout` reads 5000
  by default and 300, 30000 for `timeout=0.3`, `30`. SQLAlchemy's
  `create_engine` passes no other default: 5000. [observed:
  `sa_autocommit_false.py`; Python 3.15.3, SQLite 3.46.1 and 3.55.0, SQLAlchemy 2.1.10]
  [pins: tests/storage/test_engines.py::test_every_connection_carries_the_setting]
- `sqlite3_busy_timeout()` "sets a busy handler that sleeps for a specified
  amount of time when a table is locked", sleeping repeatedly until the
  milliseconds given have accumulated, and then lets the statement return
  `SQLITE_BUSY`; a connection has one busy handler at a time. [source:
  sqlite-busy-timeout] [source: sqlite-pragma] (`busy_timeout`)
- Errors that come from SQLite carry `sqlite_errorcode` and
  `sqlite_errorname` (since Python 3.11). [source: py-sqlite3] (Exceptions)

### SQLite: when a busy writer fails

- `SQLITE_BUSY` "can occur at any point in a transaction: when the
  transaction is first started, during any write or update operations, or
  when the transaction commits". If `BEGIN IMMEDIATE` succeeds, "SQLite
  guarantees that no subsequent operations on the same database through the
  next COMMIT will return SQLITE_BUSY". [source: sqlite-rescode] (5)
- `SQLITE_BUSY_SNAPSHOT` (517) arises in WAL mode when a connection "tries
  to promote a read transaction into a write transaction but finds that
  another database connection has already written to the database".
  [source: sqlite-rescode] (517)
- Both reach Python as `sqlite3.OperationalError` with the same message,
  "database is locked"; only `sqlite_errorname` tells `SQLITE_BUSY` (5)
  from `SQLITE_BUSY_SNAPSHOT` (517). The snapshot case failed after 0.01 s
  with a five-second timeout: the busy timeout did not delay it. [observed:
  `sa_writers.py` runs A and D; SQLAlchemy 2.1.10, Python 3.15.3, SQLite
  3.46.1 and 3.55.0]

### Per-connection settings

- `PRAGMA foreign_keys` "is a no-op within a transaction; foreign key
  constraint enforcement may only be enabled or disabled when there is no
  pending BEGIN or SAVEPOINT". [source: sqlite-pragma] (`foreign_keys`)
- Foreign key enforcement is off by default "so must be enabled separately for
  each database connection". [source: sqlite-fk] (§2)
- SQLite's WAL journaling mode "is persistent; after being set it stays in effect
  across multiple database connections and after closing and reopening the
  database". [source: sqlite-pragma] (`journal_mode`)
- When the change to WAL "could not be completed (for example, if the VFS does
  not support the necessary shared-memory primitives) then the journaling mode
  will be unchanged and the string returned from the primitive will be the prior
  journaling mode". [source: sqlite-wal] (§3) Nothing was raised: SQLite's
  `unix-dotfile` and `unix-none` file systems answered `delete`, and a database
  in memory `memory`. [observed: the script in the body of #443's fourth pull
  request; Python 3.15.3, SQLite 3.55.0]
  [pins: tests/storage/test_engines.py::test_a_database_without_a_write_ahead_log_is_refused]
- "All processes using a database must be on the same host computer; WAL does
  not work over a network filesystem", because they share memory.
  [source: sqlite-wal] (§1) Whether a given network share answers `wal` all the
  same was not tried. [unverified] A run on an NFS and an SMB mount would tell.
- With `autocommit=False`, `PRAGMA foreign_keys=ON` reads back 0 (the
  connection is already inside a database transaction); with the legacy
  default or `autocommit=True` it reads back 1. A fresh connection that set
  nothing reads 0. [observed: `stdlib_tx.py`; Python 3.15.3 with SQLite
  3.46.1 and 3.55.0, Python 3.15.2 with SQLite 3.53.1]
  [pins: tests/storage/test_engines.py::test_a_connection_whose_foreign_keys_stay_off_is_refused]
- With `autocommit=False`, `PRAGMA journal_mode=WAL` raises
  `OperationalError: cannot change into wal mode from within a transaction`,
  and the file stays in `delete` mode. [observed: `sa_autocommit_false.py`
  1c; SQLAlchemy 2.1.10, Python 3.15.3, SQLite 3.46.1 and 3.55.0]
- A SQLite built without foreign key support answers `PRAGMA foreign_keys`
  with no row at all, instead of one holding 0 or 1. [source: sqlite-fk] (§2)
- `PRAGMA query_only` "prevents data changes on database files when enabled":
  "any attempt to CREATE, DELETE, DROP, INSERT, or UPDATE will result in an
  SQLITE_READONLY error", while "You can still run a checkpoint or a COMMIT".
  [source: sqlite-pragma] (`query_only`)
- On such a connection `CREATE TABLE`, `CREATE TEMP TABLE` and `PRAGMA
  user_version = 3` failed with `SQLITE_READONLY`, "attempt to write a readonly
  database", and `PRAGMA wal_checkpoint(PASSIVE)` ran. [observed: the script
  in #443's first pull request; SQLAlchemy 2.1.10, Python 3.15.3, SQLite 3.55.0]
  [pins: tests/storage/test_engines.py::test_the_reader_refuses_a_write]

### SQLAlchemy 2.1: database transactions on the pysqlite dialect

- The section the 2.0 documentation called "Serializable isolation /
  Savepoints / Transactional DDL" is now a stub in both 2.0.59 and 2.1.10,
  pointing to a new top-level section, "Transactions with SQLite and the
  sqlite3 driver". [source: sa-sqlite] [source: sa-sqlite-20]
- That section names what the legacy mode breaks: DDL runs outside a
  database transaction unless `BEGIN` was sent first; `SELECT`
  statements are not "repeatable", "failing one of the consistency guarantees
  of SERIALIZABLE"; and a `SAVEPOINT` before a `BEGIN` does not take part
  in the enclosing database transaction. [source: sa-sqlite]
- It says the legacy mode stays the default because "disabling it will
  produce behavior that is more susceptible to locked database errors".
  [source: sa-sqlite]
- It gives two ways out: `connect_args={"autocommit": False}` on Python 3.12
  and later; or, for any release, a `connect` event that sets
  `dbapi_connection.isolation_level = None` and a `begin` event that runs
  `conn.exec_driver_sql("BEGIN")`, where "sqlite3 still emits
  COMMIT/ROLLBACK correctly". [source: sa-sqlite] (Enabling Non-Legacy SQLite
  Transactional Modes)
- `PoolEvents.connect` is "Called at the moment a particular DBAPI
  connection is first created for a given Pool". [source: sa-events]
- SQLAlchemy's driver-level `isolation_level="AUTOCOMMIT"` "is currently
  incompatible with" both of those recipes. [source: sa-sqlite]
- The SQLite dialect pages of 2.0.59 and 2.1.10 mention neither `IMMEDIATE`
  nor `EXCLUSIVE`. [source: sa-sqlite] [source: sa-sqlite-20] Putting `BEGIN
  IMMEDIATE` in the second recipe's `begin` hook works: one ORM Session
  doing a `SELECT` and then an `INSERT` sent `BEGIN IMMEDIATE`, `select`,
  `insert`, `COMMIT`, so the ORM Session's autobegin goes through the hook
  before its first statement, reads included. [observed: `sa_writers.py`
  run E; SQLAlchemy 2.1.10, Python 3.15.3, SQLite 3.46.1 and 3.55.0]
  [pins: tests/storage/test_engines.py::test_a_write_holds_off_other_writes_from_its_first_read]
- Putting `BEGIN IMMEDIATE` in a `begin` hook on an engine with
  `connect_args={"autocommit": False}` fails with `cannot start a
  transaction within a transaction`. With `autocommit=False` and no hook, an
  ORM Session's statements were `select`, `insert`, `COMMIT`, then `BEGIN`,
  `ROLLBACK`, `BEGIN` as the connection went back to the pool: an idle
  pooled connection sits inside an open, deferred `BEGIN`. [observed:
  `sa_autocommit_false.py` 1a, 1b; SQLAlchemy 2.1.10, Python 3.15.3, SQLite
  3.46.1 and 3.55.0]
- SQLAlchemy's ORM Session "cannot be shared among concurrent threads or
  asyncio tasks without careful synchronization"; one instance is used "in
  only one thread or task at a time", and the same holds for `AsyncSession`.
  [source: sa-session-basics]

### SQLAlchemy: pragmas on connect

- SQLAlchemy's foreign-key recipe is a `connect` event that runs `PRAGMA
  foreign_keys=ON`, and must run "on all connections before use – including
  the initial call to MetaData.create_all()". Its code comment says the
  sqlite3 driver "will not set PRAGMA foreign_keys" under `autocommit=False`,
  so the recipe sets `autocommit` to `True` around the pragma and back.
  [source: sa-sqlite] (Foreign Key
  Support)
- With three pooled connections held at once: a `PRAGMA foreign_keys=ON`
  run once on one connection gave `[1, 0, 0]`; a `connect` event gave
  `[1, 1, 1]`; the same event on an `autocommit=False` engine gave
  `[0, 0, 0]`; the documented toggle recipe on that engine gave `[1, 1, 1]`.
  [observed: `sa_pool_fk.py`; SQLAlchemy 2.1.10, Python 3.15.3, SQLite
  3.46.1 and 3.55.0]
  [pins: tests/storage/test_engines.py::test_every_connection_carries_the_setting]

- When a `connect` listener raises, the pool closes the connection it had just
  made. [observed: `_ConnectionRecord.__connect` in SQLAlchemy 2.1.10's
  `pool/base.py`]
  [pins: tests/storage/test_engines.py::test_a_connection_whose_foreign_keys_stay_off_is_refused]

### SQLAlchemy: seeing every statement before it runs

- `before_cursor_execute` is called with the SQL text about to be passed to the
  driver; its `context` "may be `None`". [source: sa-events]
- It is called for a Core statement, for `text()` and for `exec_driver_sql()`
  alike, and an exception raised in it keeps the statement from running.
  Options given to `execute(..., execution_options=...)` are in
  `context.execution_options` for that statement. [observed: SQLAlchemy 2.1.10,
  for #446] [pins:
  tests/storage/test_changes.py::test_a_write_past_the_path_is_refused,
  tests/storage/test_changes.py::test_a_string_sent_straight_to_the_driver_is_refused_too]

- A `PRAGMA busy_timeout = 0` sent with `exec_driver_sql` began a database
  transaction first, so the `begin` hook's `BEGIN IMMEDIATE` waited the old
  ten seconds for a held write lock before it failed. Sent on a cursor of the
  driver's connection (`Connection.connection`) before `Connection.begin()`,
  it made the same `BEGIN IMMEDIATE` fail at once. The setting stays with the
  connection when it goes back to the pool, so it has to be put back.
  [observed: a script in #279's work, SQLAlchemy 2.1.10, Python 3.15, SQLite
  3.55.0]
  [pins: tests/storage/test_engines.py::test_a_write_that_does_not_wait_fails_at_once_and_leaves_the_others_waiting]

### SQLAlchemy: pools for a file database

- For a file database the pysqlite dialect uses `QueuePool` and sets
  `check_same_thread` to `False` "unless overridden"; for `:memory:` it
  uses `SingletonThreadPool`. File databases used `NullPool` before 2.0.
  The choice is made "based on the database name alone"; `poolclass` given
  explicitly overrides it. [source: sa-sqlite] (Concurrency/Threading/Pooling
  Behavior)
- `NullPool` "incurs an extremely small performance overhead" but "may be
  beneficial to use this class if the application is experiencing issues with
  files being locked". [source: sa-sqlite]
- The default `QueuePool` for a file had `pool_size` 5, `max_overflow` 10
  and a 30-second checkout timeout; a pooled `sqlite3` connection made in
  one thread answered a query from another. [observed: `sa_pool_fk.py`;
  SQLAlchemy 2.1.10, Python 3.15.3, SQLite 3.46.1 and 3.55.0]
- When `pool_size` plus `max_overflow` connections are in use, a further
  checkout blocks for `pool_timeout` and then raises "QueuePool limit of size
  <x> overflow <y> reached, connection timed out". [source: sa-errors]
- On free-threaded builds "the sqlite3 driver may stall and then raise
  database is locked when a connection is used by different threads over
  time, as occurs when using QueuePool" (CPython issue 162919); the stated
  ways out are `connect_args={"cached_statements": 0}` or `NullPool`. The
  pinned image and uv's managed 3.15.3 are not free-threaded builds. [source: sa-sqlite] [observed:
  `env.py`, `sysconfig` `Py_GIL_DISABLED`; Python 3.15.3 with SQLite 3.46.1 and 3.55.0]

### SQLAlchemy: what an error says of the parameters

- The text of a `StatementError`, which every wrapped driver error is, holds
  the SQL statement and its parameters. With `hide_parameters=True` on
  `create_engine`, "SQL statement parameters will not be displayed in INFO
  logging nor will they be formatted into the string representation of
  StatementError objects"; the text then says `[SQL parameters hidden due to
  hide_parameters=True]`. The statement stays in it, so a value written into
  the SQL is still shown, and the error's `.params` still holds the values.
  [source: sa-create-src] [source: sa-exc-src]
  [pins: tests/storage/test_engines.py::test_a_failing_statement_does_not_say_what_it_was_given]
- A failing insert of a user, logged with its traceback, showed the issuer
  and the subject without the setting and neither with it. [observed: the pinned
  test, run before and after; SQLAlchemy 2.1.10, Python 3.15, SQLite 3.55.0]
  [pins: tests/api/test_login_database.py::test_a_user_who_cannot_be_recorded_is_told_so_and_not_logged_in]

### SQLAlchemy: how SQLITE_BUSY surfaces

- `sqlalchemy.exc.OperationalError` "Wraps a DB-API OperationalError"; the
  driver's exception is in `.orig`, and `DBAPIError.driver_exception` is
  "guaranteed to return the exception object raised by the third party
  driver in use, even when using asyncio". [source: sa-exc]
- A second writer whose `BEGIN IMMEDIATE` waited past a 0.3-second timeout
  got `sqlalchemy.exc.OperationalError` after 0.30 s, with `.orig` a
  `sqlite3.OperationalError` "database is locked", `sqlite_errorname`
  `SQLITE_BUSY`, and `.statement` `'BEGIN IMMEDIATE'`; with a five-second
  timeout the same writer waited and committed after 1.04 s, when the first
  writer's one-second hold ended. [observed: `sa_writers.py` runs A, B; WAL
  mode; SQLAlchemy 2.1.10, Python 3.15.3, SQLite 3.46.1 and 3.55.0]
- A plain `BEGIN` reader read during a held write in 0.002 s and saw only
  committed rows. Through the same `BEGIN IMMEDIATE` engine a read-only
  ORM Session also waits for the write lock: with a 0.5-second timeout it failed
  with `SQLITE_BUSY` at `BEGIN IMMEDIATE` while another thread held a database write
  transaction. [observed: `sa_writers.py` run C, `sa_autocommit_false.py`
  run 2; SQLAlchemy 2.1.10, Python 3.15.3, SQLite 3.46.1 and 3.55.0]
  [pins: tests/storage/test_engines.py::test_a_read_sees_one_state_and_neither_waits_for_a_write_nor_blocks_it]
- Two threads each ran 300 ORM Session database transactions through the
  `BEGIN IMMEDIATE` hook in WAL mode, each inserting one row into a table
  and one row into an `AUTOINCREMENT` table: 600 rows numbered 1 to 600, no
  error. That run checked order and errors; it is no benchmark. [observed:
  `sa_writers.py` run F; SQLAlchemy 2.1.10, Python 3.15.3, SQLite 3.46.1 and 3.55.0]

### Async: aiosqlite and SQLAlchemy's asyncio extension

- aiosqlite runs each connection on "a single, shared thread per
  connection" that "executes all actions within a shared request queue".
  [source: aiosqlite-docs]
- SQLAlchemy describes aiosqlite as "a wrapper around pysqlite that uses a
  background thread for each connection. It does not actually use
  non-blocking IO, as SQLite databases are not socket-based. However it does
  provide a working asyncio interface that's useful for testing and
  prototyping purposes." [source: sa-sqlite] (Aiosqlite)
- For a file database the aiosqlite dialect uses `AsyncAdaptedQueuePool`
  (since 2.0.38; `NullPool` before). [source: sa-sqlite] (Pooling Behavior)
- `connect_args={"autocommit": False}` passes through to aiosqlite, but
  setting the attribute in a `connect` hook "will only work for sqlite3, as
  aiosqlite does not yet expose this attribute on its Connection object";
  the `isolation_level = None` plus `begin` recipe works on
  `engine.sync_engine`. [source: sa-sqlite] aiosqlite 0.22.1's
  `Connection` has no `autocommit` attribute. [observed: `sa_async.py`;
  aiosqlite 0.22.1]
- SQLAlchemy's event system has no async form; events on an
  `AsyncEngine` are registered on its `sync_engine`. [source: sa-asyncio]
- Three open aiosqlite connections ran on three threads beside the main one; the `BEGIN
  IMMEDIATE` hook on `sync_engine` worked; a busy writer got
  `sqlalchemy.exc.OperationalError` whose `.orig` and `.driver_exception`
  are `sqlite3.OperationalError` with `SQLITE_BUSY`, while the event loop
  kept running. [observed: `sa_async.py`; `sqlalchemy[asyncio]` 2.1.10,
  aiosqlite 0.22.1, greenlet 3.5.6, Python 3.15.3, SQLite 3.46.1 and 3.55.0]

### SQLModel

- SQLModel "is built on top of SQLAlchemy and Pydantic", from FastAPI's
  author. [source: fa-sql]
- Its releases are still numbered 0.0.x: 0.0.48 added SQLAlchemy 2.1, 0.0.49
  Python 3.15, 0.0.50 dropped Python 3.10. [source: sqlmodel-notes]
- 0.0.45 was a breaking release: `datetime` fields now use `UTCDateTime`,
  which "requires aware datetime parameters, normalizes them to UTC, and
  returns aware UTC values from database reads, including on SQLite".
  [source: sqlmodel-notes]
- SQLModel 0.0.51 installs SQLAlchemy 2.1.10; `sqlmodel.create_engine` is
  SQLAlchemy's `create_engine`, and `sqlmodel.Session` subclasses
  SQLAlchemy's ORM Session, so every engine event and pool claim above
  applies to it. [observed: `sqlmodel_check.py`; SQLModel 0.0.51]

### FastAPI: its tutorial and its threads

- FastAPI's SQL tutorial uses SQLModel with SQLite, saying "Later, for your
  production application, you might want to use a database server like
  PostgreSQL". It creates the engine with `connect_args =
  {"check_same_thread": False}`, opens one SQLModel Session per request in a
  sync dependency with `yield`, and uses plain `def` routes that call
  `session.commit()` themselves. [source: fa-sql]
- Its reason for `check_same_thread=False`: "one single request could use
  more than one thread (for example in dependencies)". It sets no pragma,
  no busy timeout and no `BEGIN` mode, and for migrations says "you can use
  Alembic directly". [source: fa-sql]
- A `def` route "is run in an external threadpool that is then awaited";
  the same holds for `def` dependencies. [source: fa-async]
- AnyIO's default worker-thread limiter is 40. [source: anyio-threads]
  FastAPI runs a sync `yield` dependency's exit code through a fresh
  `CapacityLimiter(1)` per call, outside that limit, so that it does not wait
  "on a free thread" when the context manager has "its own internal pool
  (e.g. a database connection pool)". [source: fa-concurrency]
- Under 200 concurrent requests the start of a sync `yield` dependency ran
  on a different thread from its sync route in 199, and the route on a
  different thread from the dependency's exit in 195. [observed:
  `fastapi_threads_concurrent.py`; FastAPI 0.168.4, Starlette 1.11.2, AnyIO
  4.16.0, httpx 0.29.0, Python 3.15.3]
- So a default `sqlite3` connection opened in such a dependency fails in the
  route: of 100 concurrent requests, 98 routes raised `ProgrammingError`
  "SQLite objects created in a thread can only be used in that same thread",
  and 99 `close()` calls in the exit code did too (98 and 100 on SQLite 3.55.0). [observed:
  `stdlib_threads_fastapi.py`; FastAPI 0.168.4, Python 3.15.3, SQLite 3.46.1 and 3.55.0]
- By default "the exit code of dependencies with yield is executed after the
  response is sent to the client"; `Depends(scope="function")` ends the
  dependency "after the path operation function ends, but before the response
  is sent back". [source: fa-deps-yield] (Early exit and scope)

## Where this project departs from the subject

It does not: the engines use the second recipe under Enabling Non-Legacy
SQLite Transactional Modes, with `BEGIN IMMEDIATE` for the writer and `BEGIN`
for the reader ([Storage](../storage.md)).

## Not covered

- Throughput: no measurement here is a benchmark.
- Whether Python 3.16 makes `False` the `autocommit` default: Python's pages name
  no release; re-read its What's New when 3.16 reaches beta.
- SQLAlchemy's pooling reference page and its 2.1 changelog were not read
  (the fetch was refused); the pool defaults above are observed, not cited.
  Starlette's threadpool page did not resolve; FastAPI's source and AnyIO's
  page stand in for it.
- Alembic, and running a migration under the pragmas and `BEGIN` mode above.
- SQLite's `synchronous` setting and WAL checkpoints.
- Python's free-threaded build, beyond SQLAlchemy's warning.
- A way to begin with `IMMEDIATE` outside the legacy mode was not found.
  With `autocommit=True` a `BEGIN IMMEDIATE` of one's own is accepted, but
  `commit()` then does nothing and the database transaction stays open, so a
  `begin` hook alone would never commit. [observed: the script in #443's
  first pull request;
  Python 3.15.3, SQLite 3.55.0] A hook that also sends `COMMIT` and `ROLLBACK`
  was not tried.
