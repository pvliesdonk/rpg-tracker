# Storage

How the server keeps its data: one SQLite database (decision [0007](../decisions/0007-sqlite.md)), reached through SQLAlchemy Core, synchronously (decision [0011](../decisions/0011-database-access.md)). The [storage design](../superpowers/specs/2026-12-22-storage-design.md) is the plan for what is not built yet.

Built today: opening a database file. The server does not do it yet, and there are no tables; [#443](https://github.com/pvliesdonk/whatshisname/issues/443) goes on to add the first schema and the operator's folder.

## Opening the database

`open_database(path)` in `whatshisname.storage.engines` is the one place that opens the database. It gives a `Database` with two SQLAlchemy engines, and `close()` closes both. SQLite makes the file when there is none, but not its folder.

| | `writer` | `reader` |
|---|---|---|
| A database transaction begins with | `BEGIN IMMEDIATE` | `BEGIN` |
| So it | waits for the write before it at its start, and cannot fail half-way because another one committed | waits for no write and holds none up, and sees one state of the database from its first read on |
| Writing | allowed | refused by SQLite (`PRAGMA query_only`), so that a write sent through the wrong engine fails at once instead of skipping the wait |

Every connection of both engines gets these settings when it is made, before any database transaction:

| Setting | Value | Why |
|---|---|---|
| `foreign_keys` | on | SQLite leaves them off on each new connection |
| `journal_mode` | WAL | Reads go on during a write |
| `synchronous` | NORMAL | Small writes do not stall beside a large copy. A power loss may undo the last commits but does not damage the file (decision 0011, Durability) |
| busy timeout | 10 seconds | How long a write waits for the one before it, before it fails. A small write took at most 0.14 seconds beside a backup (decision 0011, Durability), so a longer wait means a fault, not a queue |

`tests/storage/test_engines.py` reads each one back.

## What is refused

`open_database` raises `UnusableSqliteError`, which says what is wrong, when:

- the SQLite this Python carries is older than 3.55.0 (`OLDEST_SQLITE`); no file is made then;
- `foreign_keys` does not read back as on. It is read on every new connection, and opening makes one for each engine, so this shows at the start.

A file SQLite cannot open or make, as in a folder that is missing, is its own `sqlite3.OperationalError`.

## What it rests on

Sending `BEGIN` ourselves needs the legacy way Python's `sqlite3` controls database transactions. The engines ask for it by name, so a change of Python's default does not touch them, but SQLAlchemy expects Python 3.16 to remove it. A test then fails, and decision 0011 is to be revisited. How Python, SQLAlchemy and SQLite behave here is in the [reference](reference/python-sqlite-access.md).
