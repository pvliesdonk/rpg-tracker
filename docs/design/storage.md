# Storage

How the server keeps its data: one SQLite database (decision [0007](../decisions/0007-sqlite.md)), reached through SQLAlchemy Core, synchronously (decision [0011](../decisions/0011-database-access.md)). The [storage design](../superpowers/specs/2026-12-22-storage-design.md) is the plan for what is not built yet.

Built today: finding the database in the operator's folder, making it at a first start, bringing it up to date, opening it, and backing it up. The server does this at its start ([Architecture](architecture.md), Server); a backup is also a command of its own. There are no tables, and no route uses the database yet.

## The data folder

The operator gives the server a folder with `WHATSHISNAME_DATA_DIR`, without which it does not start, and the database is `notebook.db` in it. `open_data_folder(folder)` in `whatshisname.storage.data_folder` opens it. The folder is all it has to go by, so what it holds decides (the owner, [#443](https://github.com/pvliesdonk/whatshisname/issues/443)):

| The folder | What it means | What happens |
|---|---|---|
| is not there | the volume was forgotten | refused; the server never makes the folder |
| is empty | a first start | the database is made |
| holds `notebook.db` | any later start | the database is opened, whatever else is there, unless it is at a revision this server does not know (below) |
| holds anything else | the database has gone | refused; an empty one would hide the loss |

**Empty means nothing at all.** A `backups` folder alone is refused: there was a database. So is `lost+found` alone: it means that the folder is a whole disk, and on a day that disk is not mounted, its empty mount point would pass for a first start. The operator binds a folder on the disk instead.

**A first database is made as `notebook.db.unfinished`** and renamed when it is whole. A server killed on the way leaves only files of that name, which the next start removes and makes again: they held nothing anyone wrote. They are the one exception to "nothing at all". The rename is put on the disk before the database is used, so a power loss cannot bring the unfinished name back over what users wrote since.

**A database of a newer server is refused** ([#445](https://github.com/pvliesdonk/whatshisname/issues/445)). `compare_revisions(path)` in `whatshisname.storage.revisions` reads the revision the database says it is at. One this server does not have came with a newer server, since a revision is never removed. It is asked before the first connection that sets anything, so the file stays byte for byte as it was; only after a server was killed does SQLite first write its own log back into it. A database that names no revision is refused as well: the notebook did not make it, and Alembic would take it for a new one. `whatshisname backup` does not ask, since a copy needs no knowledge of the tables: any build backs up a database of any revision, and changes nothing in it.

**A database an older server left is brought up to date** before it is opened (the owner, [#445](https://github.com/pvliesdonk/whatshisname/issues/445)); one that is up to date costs nothing but that question.

1. **A backup is made first**, with `-before-upgrade` in its name (Backups, below). Without one, nothing is upgraded and the server does not start.
2. **All revisions that are due are applied in one database transaction** (Making the database, below). When one fails, the disk fills up or the process is killed, SQLite undoes them all: the database is as it was, and the server does not start. After a failure the message names the backup.
3. **The operator can follow it** on standard error: from which revision to which, where the backup is, and that it is done. The start waits for a backup that is being made by another process, and the first line says so. `serve` gives the notebook's own logger a handler for this, since uvicorn sets up only its own, and only later; every line of it, those about a login too, begins with `whatshisname:`.

A server that fails to upgrade is started again and again by Compose's restart policy. So that this does not fill the disk with backups of the same database, a start uses the newest `-before-upgrade` backup again when the database still holds exactly what it does (`find_unchanged_backup`). Both files are read whole and compared byte for byte. Left out are only the journal mode and SQLite's own counters in the header, which a backup writes anew and which say nothing of what the database holds ([reference](reference/sqlite-backup-and-blobs.md), Observed for the backup command). In any doubt, such as another difference, a write-ahead log beside the database or a file that cannot be read, a new backup is made.

It refuses, too, a folder or a database the server's user may not read and write, a `notebook.db` of 0 bytes, which SQLite would take for a new database, and whatever SQLite itself cannot open. Every refusal is a `DataFolderError` whose message says what is wrong and, where the operator can do something, what. `tests/storage/test_data_folder.py` has each case.

How an operator makes the folder, and who should own and read it, is in the README, The data folder. `compose.yaml` binds it with `create_host_path: false`, so that Docker refuses a folder that is missing on the host instead of making it ([reference](reference/container-data-folder.md)). `make image-check` shows a first start, a second one on the same file, a backup from the running container, and the refusals of a missing folder.

Nothing notices a second server on the same folder, which decision [0003](../decisions/0003-single-server-process.md) rules out.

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
- `foreign_keys` does not read back as on. It is read on every new connection, and opening makes one for each engine, so this shows at the start;
- the database cannot be kept in WAL. SQLite does not fail then but answers with the mode it kept, so the answer is read. A file system without shared memory for the log shows this way. A network share may answer that it does, though SQLite's WAL [does not work over one](reference/python-sqlite-access.md), so this check is no proof: the database belongs on a disk of the server's own machine.

A file SQLite cannot open or make, as in a folder that is missing, is its own `sqlite3.OperationalError`.

## Backups

`whatshisname backup` copies the database into `backups`, beside it in the data folder, and prints the copy's path. It needs `WHATSHISNAME_DATA_DIR` and none of the login's settings, and is meant to be run in the server's container while the server runs; it works as well when the server is stopped. The operator schedules it, and the notebook never deletes a backup (the owner, [#444](https://github.com/pvliesdonk/whatshisname/issues/444)). Whatever keeps it from making one ends it with status 1 and a message on standard error, so that a scheduler notices. A folder that is missing or without a database is refused before anything is made: a `backups` folder alone would stand in the way of a first start.

`back_up_data_folder(folder)` in `whatshisname.storage.data_folder` checks the folder and turns a failure into a `DataFolderError`; `make_backup(database)` in `whatshisname.storage.backups` makes the copy (decision [0014](../decisions/0014-backups-and-restores.md)):

- **It is one step of SQLite's online backup API**, from a connection of its own that sets nothing on the database (`open_unchanged`). The copy is the database as it was when the step began; writes go on meanwhile and are not in it. A database that another program keeps locked fails the backup after the busy timeout, where Python would go on trying for ever.
- **It is one file that opens by itself.** The copy would say of itself that it has a write-ahead log, and SQLite then does not open it where it may write nothing beside it. So the copy is set to a rollback journal. That and SQLite's own counters in the header are all in which it differs from the database; opening it as the notebook's database sets it back to WAL.
- **It is checked** with `PRAGMA quick_check`, which reads all of it and took 2 seconds for a copy of 2 GB that took 30 ([reference](reference/sqlite-backup-and-blobs.md), Observed for the backup command). A copy that fails is no backup, and the message says that the database may be damaged.
- **It has its name only when it is whole**, checked and on the disk. Until then it is `backups/unfinished.db`. A failure, a full disk included, removes that; a killed process leaves it, and the next backup removes it. No other file in the folder is ever removed or replaced.
- **One at a time.** A backup holds a lock on the folder (`flock`), which ends with its process, so a second one waits and never takes the first one's unfinished copy for a leftover.
- **The name** is `notebook-<moment>.db`, such as `notebook-2026-12-23T03-00-00.123456Z.db`: the moment the copy was begun, in UTC to the microsecond, so names sort by time, two in one second differ, and no character is one a common file system refuses. `make_backup(database, mark="...")` adds a word after the moment that says why the backup was made. The command gives none; the backup before an upgrade is marked `before-upgrade` (The data folder, above).
- **Only the user it runs as can read it**: the copy has mode 0600 from before its first byte, and `backups` has 0700 when the command makes it. A `backups` folder that is there already keeps its rights.

`tests/storage/test_backups.py` has each of these. Putting a backup back is [#448](https://github.com/pvliesdonk/whatshisname/issues/448).

## Making the database

`make_database(path)` in `whatshisname.storage.revisions` makes a new database by applying every revision in order, with Alembic. It refuses a file that is already there, makes the new one under another name (The data folder, above), and leaves no file when a revision fails or when SQLite could not write its write-ahead log back, which the rename would leave behind. `apply_revisions(path)` underneath it applies the revisions a database lacks, all in one database transaction. It makes no backup: `open_data_folder` does, before it calls this for a database that is there.

The revisions and Alembic's environment are in `src/whatshisname/storage/migrations/` and ship in the package; there is no `alembic.ini`. Only `whatshisname.storage.revisions` runs them. The first revision makes no table: each table comes with the part that writes it.

**What holds for a revision**

- **It is never edited or removed once merged.** `main` publishes an image at every merge, so a database may already be at it. Each part that changes a table adds a revision of its own, before the first release too.
- It is written by hand, in `versions/`, numbered in order (`r0002_<what it does>.py`, `revision = "0002"`).
- It runs in a database transaction, begun with `BEGIN IMMEDIATE`, together with every other revision that is due. When one of them fails, tables, rows and the revision Alembic notes are exactly as before the first.
- Foreign keys are off while it runs, since rebuilding a table drops it. `PRAGMA foreign_key_check` runs after each revision, inside the database transaction, and a row that points at nothing fails them all (`OrphanedRowsError`).
- It has no `downgrade`: the way back is a backup.

`open_for_revisions` in `whatshisname.storage.engines` opens the database for this. It is the writer with foreign keys off, and has no other use.

**Tests of revisions** run revisions made for the test in the notebook's own environment (`tests/storage/test_revisions.py`). A test migrates to just before a revision with `apply_revisions(path, up_to=...)`, writes rows, and applies the next. The storage design names pytest-alembic for that. It is not used, since that one argument does the same. Of its four ready-made tests, one head and an upgrade from nothing are held by making the database from the notebook's own revisions, which fails when there are two last ones; downgrades do not exist here; and that declared tables and database agree is checked as below.

## Adding a table

1. **Declare it** in `whatshisname.storage.tables`, on `METADATA` and with `sqlite_strict=True`. `METADATA` names its constraints and indexes; only a CHECK needs a word of its own (`name="id"` on `list` becomes `ck_list_id`).
2. **Write the revision** that makes it. A revision never imports the declared tables, which go on changing after it; it spells out what it makes. Nor can it do what SQLite does only outside a database transaction, such as `VACUUM` or a change of `foreign_keys` or `journal_mode`: it always runs in one. Alembic's `op.create_table` names constraints by the same convention; plain SQL has to spell the names.
3. **Run the tests.** `tests/storage/test_tables.py` then holds that:
   - every declared table keeps every rule in `RULES` (`tests/storage/table_checks.py`). Today two: it is STRICT, and every constraint has a name. A rule for all tables is added there. Most CHECKs without a name do not get that far, since `METADATA` refuses them when they are declared;
   - the database the revisions make has the declared tables, no fewer and no more, and each is alike in columns and their order, types, defaults, keys, constraints and their names, the text of each CHECK, and indexes with their conditions. A column added later is therefore declared last.

The comparison is the one behind `alembic check`, called from the test. Alembic does not see all of this, STRICT, a primary key and a CHECK among it ([reference](reference/sqlite-schema-migrations.md), Alembic), so the test reads the rest from SQLite itself. Neither sees whether an index is descending or a column generated; the storage design uses neither. The text of a CHECK and an index's condition are compared as written, apart from spaces: write them the same in both places. The one table outside all this is `alembic_version`, Alembic's own, which is not STRICT.

## What it rests on

Sending `BEGIN` ourselves needs the legacy way Python's `sqlite3` controls database transactions. The engines ask for it by name, so a change of Python's default does not touch them, but SQLAlchemy expects Python 3.16 to remove it. A test then fails, and decision 0011 is to be revisited. How Python, SQLAlchemy and SQLite behave here is in the [reference](reference/python-sqlite-access.md).
