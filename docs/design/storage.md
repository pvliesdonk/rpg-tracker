# Storage

How the server keeps its data: one SQLite database (decision [0007](../decisions/0007-sqlite.md)), reached through SQLAlchemy Core, synchronously (decision [0011](../decisions/0011-database-access.md)). The [storage design](../superpowers/specs/2026-12-22-storage-design.md) is the plan for what is not built yet.

Built today: making a database file and opening it. The server does neither yet, and there are no tables; [#443](https://github.com/pvliesdonk/whatshisname/issues/443) goes on to add the operator's folder.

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

## Making the database

`make_database(path)` in `whatshisname.storage.revisions` makes a new database by applying every revision in order, with Alembic. It refuses a file that is already there, and leaves no file when a revision fails. `apply_revisions(path)` underneath it applies the revisions a database lacks. It makes no backup first, so nothing else calls it yet: bringing an existing database up to date is [#445](https://github.com/pvliesdonk/whatshisname/issues/445).

The revisions and Alembic's environment are in `src/whatshisname/storage/migrations/` and ship in the package; there is no `alembic.ini`. Only `whatshisname.storage.revisions` runs them. The first revision makes no table: each table comes with the part that writes it.

**What holds for a revision**

- **It is never edited or removed once merged.** `main` publishes an image at every merge, so a database may already be at it. Each part that changes a table adds a revision of its own, before the first release too.
- It is written by hand, in `versions/`, numbered in order (`r0002_<what it does>.py`, `revision = "0002"`).
- It is one database transaction, begun with `BEGIN IMMEDIATE`. When it fails, tables, rows and the revision Alembic notes are exactly as before, and the revisions before it stay.
- Foreign keys are off while it runs, since rebuilding a table drops it. `PRAGMA foreign_key_check` runs before it commits, and a row that points at nothing fails it (`OrphanedRowsError`).
- It has no `downgrade`: the way back is a backup.

`open_for_revisions` in `whatshisname.storage.engines` opens the database for this. It is the writer with foreign keys off, and has no other use.

**Tests of revisions** run revisions made for the test in the notebook's own environment (`tests/storage/test_revisions.py`). A test migrates to just before a revision with `apply_revisions(path, up_to=...)`, writes rows, and applies the next. The storage design names pytest-alembic for that. It is not used, since that one argument does the same. Of its four ready-made tests, one head and an upgrade from nothing are held by making the database from the notebook's own revisions, which fails when there are two last ones; downgrades do not exist here; and that declared tables and database agree is checked as below.

## Adding a table

1. **Declare it** in `whatshisname.storage.tables`, on `METADATA` and with `sqlite_strict=True`. `METADATA` names its constraints and indexes; only a CHECK needs a word of its own (`name="id"` on `list` becomes `ck_list_id`).
2. **Write the revision** that makes it. A revision never imports the declared tables, which go on changing after it; it spells out what it makes. Alembic's `op.create_table` names constraints by the same convention; plain SQL has to spell the names.
3. **Run the tests.** `tests/storage/test_tables.py` then holds that:
   - every declared table keeps every rule in `RULES` (`tests/storage/table_checks.py`). Today two: it is STRICT, and every constraint has a name. A rule for all tables is added there. Most CHECKs without a name do not get that far, since `METADATA` refuses them when they are declared;
   - the database the revisions make has the declared tables, no fewer and no more, and each is alike in columns and their order, types, defaults, keys, constraints and their names, the text of each CHECK, and indexes with their conditions. A column added later is therefore declared last.

The comparison is the one behind `alembic check`, called from the test. Alembic does not see all of this, STRICT, a primary key and a CHECK among it ([reference](reference/sqlite-schema-migrations.md), Alembic), so the test reads the rest from SQLite itself. Neither sees whether an index is descending or a column generated; the storage design uses neither. The text of a CHECK and an index's condition are compared as written, apart from spaces: write them the same in both places. The one table outside all this is `alembic_version`, Alembic's own, which is not STRICT.

## What it rests on

Sending `BEGIN` ourselves needs the legacy way Python's `sqlite3` controls database transactions. The engines ask for it by name, so a change of Python's default does not touch them, but SQLAlchemy expects Python 3.16 to remove it. A test then fails, and decision 0011 is to be revisited. How Python, SQLAlchemy and SQLite behave here is in the [reference](reference/python-sqlite-access.md).
