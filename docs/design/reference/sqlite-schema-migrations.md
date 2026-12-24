---
type: Reference
title: Changing an SQLite schema over time, and the Python migration tools
description: SQLite's ALTER TABLE, its 12-step rebuild and foreign keys during it, DDL in a database transaction, user_version, Python's sqlite3 with DDL, and how Alembic, yoyo-migrations, numbered SQL files and sqlite-utils run a multi-table migration in one database transaction.
subject_version: "SQLite 3.46.1 (python:3.15-slim, Python 3.15.1) and 3.55.0 (uv's managed Python 3.15.3 in ghcr.io/astral-sh/uv:0.13.17-trixie-slim) observed, 3.53.1 for contrast; sqlite.org docs at 3.55.0; Python 3.15; Alembic 1.20.1; SQLAlchemy 2.1.10; yoyo-migrations 9.0.0; sqlite-utils 4.4; pytest-alembic 0.13.2"
valid_for: "SQLite 3.46 to 3.55 (python:3.15-slim and uv's managed Python 3.15.3); Python 3.15; Alembic 1.20.x; SQLAlchemy 2.1.x; yoyo-migrations 9.x; sqlite-utils 4.x"
generated:
  by: process:researching-references
  at: 2026-12-22T08:37:17+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:37:17+01:00
status: stable
sources:
  - id: sqlite-altertable
    title: SQLite, "ALTER TABLE"
    resource: https://www.sqlite.org/lang_altertable.html
    accessed: 2026-12-21
  - id: sqlite-pragma
    title: SQLite, "Pragma statements"
    resource: https://www.sqlite.org/pragma.html
    accessed: 2026-12-21
  - id: sqlite-foreignkeys
    title: SQLite, "SQLite Foreign Key Support"
    resource: https://www.sqlite.org/foreignkeys.html
    accessed: 2026-12-21
  - id: sqlite-droptable
    title: SQLite, "DROP TABLE"
    resource: https://www.sqlite.org/lang_droptable.html
    accessed: 2026-12-21
  - id: sqlite-transaction
    title: SQLite, "Transaction"
    resource: https://www.sqlite.org/lang_transaction.html
    accessed: 2026-12-21
  - id: sqlite-changes
    title: SQLite, "Release History"
    resource: https://www.sqlite.org/changes.html
    accessed: 2026-12-21
  - id: py-sqlite3
    title: Python 3.15 documentation, sqlite3
    resource: https://docs.python.org/3.15/library/sqlite3.html
    accessed: 2026-12-21
  - id: sa-sqlite
    title: SQLAlchemy 2.1 documentation, SQLite dialect
    resource: https://docs.sqlalchemy.org/en/21/dialects/sqlite.html
    accessed: 2026-12-21
  - id: alembic-pypi
    title: PyPI, alembic 1.20.1 (22 October 2026)
    resource: https://pypi.org/project/alembic/
    accessed: 2026-12-21
  - id: alembic-batch
    title: Alembic documentation, "Running Batch Migrations for SQLite"
    resource: https://alembic.sqlalchemy.org/en/latest/batch.html
    accessed: 2026-12-21
  - id: alembic-ops
    title: Alembic documentation, "Operation Reference"
    resource: https://alembic.sqlalchemy.org/en/latest/ops.html
    accessed: 2026-12-21
  - id: alembic-runtime
    title: Alembic documentation, "Runtime Objects"
    resource: https://alembic.sqlalchemy.org/en/latest/api/runtime.html
    accessed: 2026-12-21
  - id: alembic-autogen
    title: Alembic documentation, "Auto Generating Migrations"
    resource: https://alembic.sqlalchemy.org/en/latest/autogenerate.html
    accessed: 2026-12-21
  - id: alembic-naming
    title: Alembic documentation, "The Importance of Naming Constraints"
    resource: https://alembic.sqlalchemy.org/en/latest/naming.html
    accessed: 2026-12-21
  - id: alembic-cookbook
    title: Alembic documentation, "Cookbook"
    resource: https://alembic.sqlalchemy.org/en/latest/cookbook.html
    accessed: 2026-12-21
  - id: alembic-changelog
    title: Alembic documentation, "Changelog"
    resource: https://alembic.sqlalchemy.org/en/latest/changelog.html
    accessed: 2026-12-21
  - id: pytest-alembic
    title: PyPI, pytest-alembic 0.13.2
    resource: https://pypi.org/project/pytest-alembic/
    accessed: 2026-12-21
  - id: yoyo-docs
    title: yoyo-migrations documentation, latest
    resource: https://ollycope.com/software/yoyo/latest/
    accessed: 2026-12-21
  - id: yoyo-pypi
    title: PyPI, yoyo-migrations 9.0.0
    resource: https://pypi.org/project/yoyo-migrations/
    accessed: 2026-12-21
  - id: sqlite-utils-api
    title: sqlite-utils documentation (stable), Python API
    resource: https://sqlite-utils.datasette.io/en/stable/python-api.html
    accessed: 2026-12-21
  - id: sqlite-utils-pypi
    title: PyPI, sqlite-utils 4.4
    resource: https://pypi.org/project/sqlite-utils/
    accessed: 2026-12-21
---

# Changing an SQLite schema over time, and the Python migration tools

How an SQLite schema is changed once data is in it, and how four Python
approaches run a migration: Alembic, yoyo-migrations, numbered SQL files
counted by `PRAGMA user_version`, and sqlite-utils' `transform`. The
question behind it: can one migration reshape data across several tables,
all or nothing, and how is that tested. What it means for the notebook is in
research issue #390, not here.

## Scope

- Covers: ALTER TABLE; the 12-step rebuild and foreign keys during it; the
  pragmas involved; DDL inside a database transaction; Python's `sqlite3`
  with DDL; Alembic's batch mode, database transactions, data steps,
  autogenerate and testing; yoyo-migrations; numbered SQL files;
  sqlite-utils; one end-to-end run of SQLAlchemy and Alembic on 3.55.0.
- Does not cover: migrating while the server serves, downgrades, ORMs,
  Django, and speed on large tables. SQLite's single writer and Python's
  database-transaction modes for ordinary writes are in
  [database-commit-order.md](database-commit-order.md); how the earlier
  states of rows survive a schema migration is in
  [keeping-earlier-versions.md](keeping-earlier-versions.md).
- Depended on by: `src/whatshisname/storage/engines.py`, `revisions.py` and
  `migrations/env.py` beside it, on the combined run, and
  [`docs/design/storage.md`](../storage.md); and
  `tests/storage/table_checks.py`, on what Alembic compares. Informed research issue #390 and decision
  [0007](../../decisions/0007-sqlite.md).

Observations ran on 21 December 2026, with scripts kept in the working notes on issue #390, not in the
repository, in the current image `python:3.15-slim` (Python 3.15.1, Debian's
SQLite 3.46.1), and on 22 December 2026 again, every script, with uv's managed
Python 3.15.3 (SQLite 3.55.0) in `ghcr.io/astral-sh/uv:0.13.17-trixie-slim`,
the image's planned base. The SQLite-only scripts also ran on Python 3.15.2
with SQLite 3.53.1. Results were alike on every version unless a claim says
otherwise, and `obs_twelve_step.py` ran on `:memory:` and on a WAL file, alike. The fixture
tables are `campaign`, `journal` and `entry`, where `entry` holds a
composite foreign key `(journal_id, campaign_id)` to
`journal(id, campaign_id)`.

## Claims

### What ALTER TABLE does

- SQLite's ALTER TABLE can rename a table, rename a column, add a column or drop a column; "The only schema altering commands directly supported by SQLite" are those four. [source: sqlite-altertable] (§1, §8)
- ALTER TABLE edits the stored CREATE text and reparses the whole schema; it "might not detect or change implicit references" such as NATURAL JOIN or `SELECT *` in views. [source: sqlite-altertable] (§1.1, §5.1)
- RENAME COLUMN came in 3.25.0 (2018-09-15) and DROP COLUMN in 3.35.0 (2021-03-12). [source: sqlite-changes]
- Since 3.26.0, renaming a table rewrites FOREIGN KEY references to it in other tables whether or not `foreign_keys` is on; only with `foreign_keys` off does `PRAGMA legacy_alter_table=ON` stop that. The pragma "is a per-connection setting" and "New applications should leave this flag turned off". [source: sqlite-altertable] (§2) [source: sqlite-pragma]
- Between 3.46.1 and 3.55.0 the release notes also list: 3.54.0 refuses to add, drop or rename columns named ROWID, _ROWID_ or OID, and 3.55.0 makes RENAME COLUMN update a self-join's USING clause and fail where a USING or NATURAL JOIN rename cannot be done correctly. Neither was observed. [source: sqlite-changes]
- RENAME COLUMN rewrites the column's name in the table, its indexes, triggers and views, and fails without applying anything if that would make a trigger or view ambiguous. [source: sqlite-altertable] (§3) Renaming a parent's key column rewrote the child's references to it, column-level and table-level alike. [observed: obs_ddl_transactions.py part e, SQLite 3.46.1, 3.53.1 and 3.55.0]
- ADD COLUMN appends a column and refuses a PRIMARY KEY or UNIQUE column, a CURRENT_TIMESTAMP-style or parenthesised default, NOT NULL without a non-NULL default, REFERENCES with a non-NULL default while foreign keys are on, and a STORED generated column; since 3.37.0 an added CHECK is tested against existing rows. Without constraints it rewrites no row. [source: sqlite-altertable] (§4) Each refusal tried reproduced on 3.46.1, the CHECK one as "CHECK constraint failed"; the parenthesised default was not tried. [observed: obs_ddl_transactions.py part e, SQLite 3.46.1, 3.53.1 and 3.55.0]
- DROP COLUMN fails for a column that is (part of) the PRIMARY KEY, UNIQUE, indexed, or named in a partial index, another column's CHECK, a foreign key, a generated column, a trigger or a view. [source: sqlite-altertable] (§5) A column in a table-level `FOREIGN KEY (...)` clause could not be dropped, but one whose own definition carried `REFERENCES` could, taking that foreign key with it. [observed: obs_ddl_transactions.py part e, SQLite 3.46.1, 3.53.1 and 3.55.0]
- ALTER TABLE ... ALTER COLUMN ... SET NOT NULL and DROP NOT NULL arrived in 3.53.0 (2026-04-09); the release notes say ALTER TABLE may now add and remove NOT NULL and CHECK constraints. [source: sqlite-altertable] (§6) [source: sqlite-changes] SQLite 3.46.1 rejects both `ALTER COLUMN ... DROP NOT NULL` and `ADD CONSTRAINT ... CHECK (...)` as syntax errors; 3.53.1 and 3.55.0 accept both. This is the one observed result that differs between 3.46.1 and 3.55.0. [observed: obs_ddl_transactions.py part e, SQLite 3.46.1, 3.53.1 and 3.55.0]

### The 12-step rebuild and foreign keys

- For anything else, such as a new type, key, CHECK, FOREIGN KEY or NOT NULL, SQLite documents twelve steps: `foreign_keys` off; BEGIN; note indexes, triggers and views; CREATE `new_X`; INSERT ... SELECT from `X`; DROP `X`; rename `new_X` to `X`; recreate indexes, triggers and views; recreate affected views; `PRAGMA foreign_key_check`; COMMIT; `foreign_keys` back on. [source: sqlite-altertable] (§8)
- The order matters: create the new table under a temporary name and rename it into place; renaming the old table first "might corrupt references to that table in triggers, views, and foreign key constraints". [source: sqlite-altertable] (§8, Caution) With foreign keys off on 3.46.1, the wrong order left the child's constraint pointing at the renamed old table (`REFERENCES "old_journal"`), and `foreign_key_check` reported every child row. [observed: obs_twelve_step.py case G, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A shorter procedure that edits `sqlite_schema` under `writable_schema=ON` fits only alterations that leave stored content alone, and a mistake in it "will render the database corrupt". [source: sqlite-altertable] (§8)
- `PRAGMA foreign_keys` "is a no-op within a transaction", silently; enforcement is off by default and set per connection. [source: sqlite-pragma] [source: sqlite-foreignkeys] (§2)
- With foreign keys on, `DROP TABLE` runs an implicit DELETE that fires the referencing tables' actions, fails at once on an immediate constraint, and fails a deferred one at COMMIT if "the violations still exist when the transaction is committed". [source: sqlite-droptable] [source: sqlite-foreignkeys] (§5)
- Rebuilding the parent `journal` with foreign keys left on, in one database transaction: with the default NO ACTION the DROP failed with "FOREIGN KEY constraint failed"; with ON DELETE CASCADE every row of `entry` was deleted and the rebuild committed without an error. [observed: obs_twelve_step.py cases A and B, SQLite 3.46.1, 3.53.1 and 3.55.0]
- With foreign keys off before BEGIN, the same rebuild, filling a new NOT NULL column from `campaign` in its INSERT ... SELECT, kept every child row; when the copy left out a parent row, `foreign_key_check` named the orphaned child row before COMMIT. [observed: obs_twelve_step.py cases C and C2, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `PRAGMA defer_foreign_keys=ON` defers every foreign key to the outermost COMMIT; setting it to 0 "resets the internal foreign-key tracking state of the database connection, so that it becomes possible to commit the current transaction even if there are foreign key violations." [source: sqlite-pragma]
- With foreign keys on and `defer_foreign_keys` on, the NO ACTION rebuild ran every step, `foreign_key_check` just before COMMIT returned nothing, and COMMIT still failed with "FOREIGN KEY constraint failed". Setting `defer_foreign_keys` off before COMMIT let it commit, also in a run whose copy had orphaned a child row that `foreign_key_check` then reported. With ON DELETE CASCADE, deferral did not stop the implicit DELETE from removing every child row. [observed: obs_twelve_step.py cases D0, D, D3, D4 and E, SQLite 3.46.1, 3.53.1 and 3.55.0] That the COMMIT counts the violations of the DROP's implicit DELETE, and that the later rename does not clear them, is an inference from these runs; no page read says so.
- A view that names the rebuilt table makes step 7 fail when `legacy_alter_table` is off: `ALTER TABLE new_journal RENAME TO journal` failed with "error in view entry_count: no such table: main.journal". The rebuild went through with `legacy_alter_table=ON`, or with the view dropped before the DROP and recreated after the rename. [observed: obs_twelve_step.py cases F1, F2 and F3, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A rebuild loses AUTOINCREMENT's high-water mark: after the top row (id 3) was deleted, a rebuild copying the remaining rows left `sqlite_sequence` at 2 for the renamed table, and the next insert got id 3 again. Copying the old `sqlite_sequence` value to the new table inside the rebuild kept it at 3, and the next insert got 4. [observed: obs_twelve_step.py cases J1 and J2, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Rebuilding the child `entry`, which holds the composite foreign key, succeeded with foreign keys on inside one database transaction: dropping a child table orphans nothing. [observed: obs_twelve_step.py case H, SQLite 3.46.1, 3.53.1 and 3.55.0]

### DDL inside a database transaction, user_version and schema_version

- CREATE and DROP start a database write transaction like any write. [source: sqlite-transaction] (§2.1) No page read says outright that DDL rolls back.
- Inside `BEGIN` ... `ROLLBACK`, a CREATE TABLE, an ADD COLUMN, a table rename, a `PRAGMA user_version` write and an INSERT were all undone, and `schema_version` went from 1 to 4 and back to 1. The same held on a WAL file reopened after the rollback. [observed: obs_ddl_transactions.py parts a and g, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A twelve-step rebuild followed by an UPDATE of another table, a `user_version` write and a failing statement, all in one database transaction, rolled back to the old schema, the old rows and `user_version` 0. [observed: obs_twelve_step.py case I, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `user_version`, at offset 60 of the header, "is available to applications to use however they want". [source: sqlite-pragma]
- `schema_version` (offset 40) is SQLite's own counter of schema alterations; reading it is safe, setting it can corrupt the database. [source: sqlite-pragma]

### Python's sqlite3 and DDL

- `Connection.autocommit` defaults to `LEGACY_TRANSACTION_CONTROL`, and "The default will change to False in a future Python release." [source: py-sqlite3] (connect) SQLAlchemy's documentation names Python 3.16 for that change. [source: sa-sqlite]
- In legacy mode, sqlite3 opens a database transaction implicitly only before INSERT, UPDATE, DELETE or REPLACE; "for other statements, no implicit transaction handling is performed". Since Python 3.6 it no longer commits before DDL. [source: py-sqlite3] (Transaction control via the isolation_level attribute)
- So in legacy mode a CREATE TABLE issued first survives `rollback()`, while one issued after an INSERT is rolled back with it. [observed: obs_ddl_transactions.py part b, SQLite 3.46.1, 3.53.1 and 3.55.0]
- With `autocommit=False`, "sqlite3 ensures that a transaction is always open", opening it with `BEGIN DEFERRED` at connect and after every commit or rollback. [source: py-sqlite3] Because one is always open, `PRAGMA foreign_keys` set on such a connection had no effect; it took effect only after switching `autocommit` to True, setting it, and switching back. [observed: obs_ddl_transactions.py part d, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `executescript()` commits a pending database transaction first only under `LEGACY_TRANSACTION_CONTROL`; "No other implicit transaction control is performed". [source: py-sqlite3] (Cursor.executescript) Under legacy control a pending INSERT survived a later `rollback()` after an `executescript`; with `autocommit` False or True it was rolled back. [observed: obs_ddl_transactions.py part c, SQLite 3.46.1, 3.53.1 and 3.55.0]
- An `executescript` whose script opens with BEGIN and fails halfway stops at the failing statement and leaves that database transaction open, with the earlier statements of the script applied but uncommitted; `rollback()` then undid them, the ADD COLUMN included. [observed: obs_ddl_transactions.py part f, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Alembic

- The current release is Alembic 1.20.1 (Python 3.10 or later); the online changelog already shows an unreleased 1.20.2. [source: alembic-pypi] [source: alembic-changelog]
- Batch mode is "move and copy": `op.batch_alter_table(name)` reflects the table, creates the changed copy, copies rows, drops the old table and renames the new one. On SQLite it recreates only when the batch holds more than `add_column`, `create_index` or `drop_index`; `render_as_batch=True` makes autogenerate write such blocks. [source: alembic-batch] [source: alembic-ops]
- Batch operations "do not work with foreign keys that enforce referential integrity" when other tables reference the table; on SQLite `PRAGMA foreign_keys` "must be disabled when the workflow mode proceeds". [source: alembic-batch] (Dealing with Referencing Foreign Keys)
- `drop_constraint` cannot target SQLite's unnamed constraints; `batch_alter_table(naming_convention=...)` names them, and the naming page recommends a convention on the MetaData. Unnamed CHECKs are left out of the recreated table (with a warning since 1.20). [source: alembic-batch] [source: alembic-naming]
- A batch on `entry` (temporary table `_alembic_tmp_entry`, not the documentation's `_alembic_batch_temp`) kept the named composite constraint `fk_entry_journal` and dropped the unnamed `CHECK (length(body) > 0)`, with the 1.20 warning. [observed: obs_alembic_batch.py scenario 1, SQLite 3.46.1 and 3.55.0, Alembic 1.20.1 with SQLAlchemy 2.1.10]
- With foreign keys on, a batch on the parent `journal` failed at its DROP with NO ACTION, and with ON DELETE CASCADE succeeded and deleted every row of `entry`; with them off, every row stayed. [observed: obs_alembic_batch.py scenarios 2, 3 and 4, SQLite 3.46.1 and 3.55.0, Alembic 1.20.1]
- Alembic's SQLite implementation has `transactional_ddl = False`, and the runner prints "Will assume non-transactional DDL." In that case `begin_transaction()` gives a "do nothing" context manager for the whole run and Alembic begins one SQLAlchemy database transaction per revision. `transactional_ddl=True` in `context.configure` makes it begin one for the whole run, and `transaction_per_migration=True` one per revision. [source: alembic-runtime] [source: alembic-cookbook] [observed: dump_alembic_source.py, Alembic 1.20.1 on Python 3.15.1 and 3.15.3 source of MigrationContext.begin_transaction and run_migrations]
- With the defaults, SQLAlchemy over legacy sqlite3, a revision that ran ADD COLUMN, an UPDATE and CREATE TABLE and then raised left the ADD COLUMN applied and the rest rolled back: the driver sent the ADD COLUMN before any BEGIN, which the UPDATE opened. `alembic_version` still named the previous revision. [observed: obs_alembic_batch.py scenario 5 with the sqlite3 trace callback, SQLite 3.46.1 and 3.55.0, Alembic 1.20.1]
- With the defaults, the failed parent batch left `_alembic_tmp_journal` behind (its CREATE ran before any BEGIN; Alembic's cleanup DROP was rolled back), and the next upgrade failed with "table _alembic_tmp_journal already exists". [observed: obs_alembic_batch.py scenario 2 with the trace callback, SQLite 3.46.1 and 3.55.0, Alembic 1.20.1]
- SQLAlchemy says legacy sqlite3 gives "Incorrect support for transactional DDL", cured by `connect_args={"autocommit": False}` or by `isolation_level = None` with BEGIN from an event hook. [source: sa-sqlite]
- With `connect_args={"autocommit": False}`, the failing revision rolled back whole (one revision held two batches on `entry`, an UPDATE between them and an UPDATE of `campaign`, all undone together in scenario 7); upgrading r1 to r4 in one run kept r1 to r3 and rolled back r4; adding `transactional_ddl=True` rolled back the whole run, leaving an empty database. [observed: obs_alembic_batch.py scenarios 6, 6b and 7, SQLite 3.46.1 and 3.55.0, Alembic 1.20.1]
- With `autocommit=False`, a `PRAGMA foreign_keys=ON` sent in a connect event had no effect, and an `op.execute("pragma foreign_keys = off")` inside a revision left it on, so a parent batch with ON DELETE CASCADE deleted every child row. Under legacy sqlite3 the same pragma took effect and the rows stayed, because it was the revision's first statement and no DML had yet opened a database transaction; after an INSERT it is a no-op (part d of obs_ddl_transactions.py). [observed: obs_alembic_batch.py scenarios 8, 8b, 9 and 10, SQLite 3.46.1 and 3.55.0, Alembic 1.20.1]
- A revision reshapes data with `op.execute()` (a string or a Core statement), `op.get_bind()` for parameters, or `op.bulk_insert()`, with tables defined in the script "rather than imported from a module that may break compatibility with older migrations". [source: alembic-ops] The cookbook calls data migrations inside Alembic's versioning "not in fact advisable in the general case", and suggests a separate script between two revisions instead. [source: alembic-cookbook]
- Autogenerate detects added and removed tables and columns, nullability, and basic index, unique and foreign-key differences; column types too unless turned off, and server defaults and named CHECKs (by name only) when turned on. A renamed table or column comes out as a drop and an add, and unnamed constraints are missed; "It is always necessary to manually review and correct the candidate migrations". [source: alembic-autogen]
- Alembic's comparison, with server defaults on, reported no difference between a database and declared tables that differed only in STRICT, the order of the columns, AUTOINCREMENT, a column's collation, the columns of a primary key, a CHECK, the order of a UNIQUE's columns, the condition of a partial index, a descending index, a generated column or a foreign key's name. It reported another type, nullability, default, column or table, another foreign key action or deferral, and another uniqueness or column order of an index. [observed: `tests/storage/table_checks.py` and the script in the body of #443's third pull request; SQLite 3.55.0, Alembic 1.20.1 with SQLAlchemy 2.1.10] [pins: tests/storage/test_tables.py::test_a_table_that_departs_is_found, tests/storage/test_tables.py::test_a_database_with_the_declared_tables_is_no_different]
- The plugin `alembic.ext.checkconstraint_byname`, off by default, adds named CHECKs to it, by their name only. [source: alembic-autogen] With it, another text under the same name was still not reported. [observed: the same script]
- A naming convention whose CHECK name holds `%(constraint_name)s` makes SQLAlchemy refuse a CHECK without a name when the table is declared; one that comes from `Boolean` or `Enum` with `create_constraint=True` is refused only when the table is made. [observed: the same script, SQLAlchemy 2.1.10] [pins: tests/storage/test_tables.py::test_a_check_cannot_be_declared_without_a_name, tests/storage/test_tables.py::test_a_check_that_comes_with_a_type_is_found]
- `op.add_column` with a column that has a named CHECK writes the CHECK into the `ALTER TABLE ... ADD COLUMN`, and the convention applies to its name as well: `name="request_id"` became `ck_change_request_id`. SQLite puts the column after the others and before the table's constraints. [observed: for #451, Alembic 1.20.1, SQLite 3.55.0] [pins: tests/storage/test_tables.py::test_the_revisions_make_the_declared_tables]
- `op.create_table` names constraints by the convention of `target_metadata`. [observed: Alembic 1.20.1] [pins: tests/storage/test_revisions.py::test_what_a_revision_makes_is_named_as_the_declared_tables_are]
- `alembic check` fails when autogenerate would write new operations; `alembic current --check-heads` fails when the database is not at head. [source: alembic-autogen] [source: alembic-cookbook]
- pytest-alembic 0.13.2 (Python 3.10 to 3.15, Alembic 1.9 or later) has built-in tests for a single head, base-to-head upgrade, models matching migrations and downgrades. Its `alembic_runner` fixture can migrate up to just before a revision, insert rows, and migrate one step, so a data migration is tested against chosen rows. [source: pytest-alembic]

### In combination: SQLAlchemy 2.1, Alembic 1.20.1 and SQLite 3.55.0

The run used the tables `campaign`, `list` (STRICT, 16-byte BLOB ids checked by a named CHECK, a named `UNIQUE (campaign_id, id)`), `entity` (named composite foreign key `(campaign_id, list_id)` to `list(campaign_id, id)`, no ON DELETE action), `entity_version` (the same columns plus `change_number` and `removed`), and a `change` table numbered by `INTEGER PRIMARY KEY`, beside a variant with AUTOINCREMENT.

- Engine settings, both for the application and for migrations: `isolation_level = None` on the DBAPI connection in a connect event, `PRAGMA foreign_keys`, `journal_mode = wal` and `synchronous = normal` in the same event, and a `begin` event that sends `BEGIN IMMEDIATE`. The migration engine differs only in setting `foreign_keys` OFF in its connect event, outside any database transaction. The environment passes the connection to `context.configure` with an `on_version_apply` callback that runs `PRAGMA foreign_key_check` and raises when it reports a row. [observed: obs_end_to_end.py, SQLite 3.55.0 on Python 3.15.3, Alembic 1.20.1 with SQLAlchemy 2.1.10]
- Each revision ran inside exactly one `BEGIN IMMEDIATE` ... `COMMIT`, or `ROLLBACK` on failure, with Alembic's default `transactional_ddl`. The `on_version_apply` callback runs inside that database transaction, before its COMMIT. Any statement on such a connection, a PRAGMA read included, began a `BEGIN IMMEDIATE`. [observed: obs_end_to_end.py, SQLite 3.55.0 on Python 3.15.3, Alembic 1.20.1 with SQLAlchemy 2.1.10]
- One revision rebuilt `list` with `batch_alter_table(recreate="always")`, added a NOT NULL `sort_key` worked out from `title` to `entity` and `entity_version` (add nullable, UPDATE, then a batch to NOT NULL), and trimmed `title` in both tables. When it raised at its end, or when it orphaned a child row and the `foreign_key_check` callback raised, the schema, every row, `alembic_version` and `sqlite_sequence` matched the state before, and no `_alembic_tmp_` table was left. [pins: tests/storage/test_revisions.py::test_a_revision_that_fails_leaves_the_database_as_it_was] A new application connection read `foreign_keys` 1, `journal_mode` wal and `synchronous` 1, and refused an orphaned insert. [observed: obs_end_to_end.py, SQLite 3.55.0 on Python 3.15.3, Alembic 1.20.1 with SQLAlchemy 2.1.10]
- When it succeeded, the child rows were intact, `foreign_key_check` was empty and foreign keys were still enforced on the application's connections. [pins: tests/storage/test_revisions.py::test_a_revision_rebuilds_a_table_that_others_point_at] The rebuilt tables kept STRICT, the named CHECK, the named UNIQUE and the named composite foreign key, and both tables held the reshaped rows. [observed: obs_end_to_end.py, SQLite 3.55.0 on Python 3.15.3, Alembic 1.20.1 with SQLAlchemy 2.1.10]
- The batch rebuild of `change` kept `number` as the rowid (`number INTEGER, PRIMARY KEY (number)`), and the next insert got 6 after rows 1 to 5. The batch rebuild of the AUTOINCREMENT variant dropped the AUTOINCREMENT keyword and its `sqlite_sequence` row, so after row 5 had been deleted the next insert got 5 again. [observed: obs_end_to_end.py, SQLite 3.55.0 on Python 3.15.3, Alembic 1.20.1 with SQLAlchemy 2.1.10]

- When the first revision of a new file raises, Alembic's version table goes too: the file is left without any table. [observed: `apply_revisions` on a new file with one raising revision, for #443; SQLite 3.55.0 on Python 3.15.3, Alembic 1.20.1 with SQLAlchemy 2.1.10]
- With `transactional_ddl=True` in `context.configure`, on the same engine settings, two revisions that were due ran inside one `BEGIN IMMEDIATE` ... `COMMIT`, with the `on_version_apply` callback after each. When the second raised, or orphaned a row, one `ROLLBACK` undid both, and the database file was byte for byte as before. [observed: the script in the body of #445's first pull request, 23 December 2026; SQLite 3.55.0 on Python 3.15.3, Alembic 1.20.1 with SQLAlchemy 2.1.10] [pins: tests/storage/test_revisions.py::test_a_failure_undoes_the_revisions_applied_before_it]
- Alembic needs no ini file, and no `script.py.mako` to apply revisions: a `Config()` made in code with `script_location`, `version_locations` and `path_separator` set, and the connection in its `attributes`, is enough. [observed: `src/whatshisname/storage/revisions.py`, Alembic 1.20.1] [pins: tests/storage/test_revisions.py::test_the_package_as_installed_makes_the_database]

### yoyo-migrations

- The current release is 9.0.0 (August 2024); the online changelog stops at 8.2.0. A migration is a `.sql` file or Python `step(...)` calls, whose apply may be a function taking the connection. [source: yoyo-pypi] [source: yoyo-docs]
- "Each migration runs in a separate transaction. Savepoints are used to isolate steps within each migration", and an error in a step without `ignore_errors` rolls back the whole migration; `__transactional__ = False` turns this off. [source: yoyo-docs] (Transactions)
- The 9.0.0 SQLite backend opens its own connection with `cache=shared` and sets `isolation_level = None`, so the driver adds no BEGIN of its own. [observed: obs_yoyo.py printing yoyo.backends.core.sqlite3, SQLite 3.46.1 and 3.55.0, yoyo-migrations 9.0.0]
- A Python migration that rebuilt `entry` (CREATE, INSERT ... SELECT, DROP, RENAME), updated `campaign` and added a column to `journal` was undone entirely when a later step raised, and `_yoyo_migration` did not record it; without the failure every step applied. `foreign_keys` read 0 on yoyo's connection. [observed: obs_yoyo.py, SQLite 3.46.1 and 3.55.0, yoyo-migrations 9.0.0]

### Numbered SQL files and user_version

- No tool is needed to number SQL files and record the last one applied in `user_version`: the header field is free for the application, and a `user_version` write commits or rolls back with the rest of its database transaction. [source: sqlite-pragma] [observed: obs_ddl_transactions.py parts a and g, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Run through `executescript` under legacy control, such a file first commits whatever the connection had pending, and if it fails halfway it leaves its own BEGIN open until the caller rolls back. [source: py-sqlite3] [observed: obs_ddl_transactions.py parts c and f, SQLite 3.46.1, 3.53.1 and 3.55.0]

### sqlite-utils' transform

- sqlite-utils 4.4 requires Python 3.11 or later. [source: sqlite-utils-pypi]
- `table.transform()` runs create, copy, drop and rename in a database transaction; it changes types, names, columns, keys, NOT NULL, defaults, order and STRICT, keeps CHECKs, and `before_swap=` runs a function on the filled new table inside the same database transaction. It "does not automatically upgrade indexes, views or triggers". [source: sqlite-utils-api]
- Every write method commits on its own unless called inside `db.atomic()`, which groups them into one database transaction and nests with savepoints. A connection opened with `autocommit=True` or `autocommit=False` is refused with a `TransactionError`. [source: sqlite-utils-api] (Transactions and saving your changes) [observed: obs_sqlite_utils.py, SQLite 3.46.1 and 3.55.0, sqlite-utils 4.4]
- Outside a database transaction, `transform` turns `foreign_keys` off for its duration and runs `foreign_key_check` before committing. Inside one, it uses `defer_foreign_keys` for referencing keys with NO ACTION or RESTRICT and refuses with `TransactionError` when a referencing key has CASCADE, SET NULL or SET DEFAULT. [source: sqlite-utils-api] (Foreign keys and transactions)
- Each of those cases reproduced on `journal`, with the composite key from `entry` intact afterwards. In its source, the deferred path runs `foreign_key_check`, raises if it reports anything, and then sets `defer_foreign_keys` off, which is the reset the SQLite caution describes. [observed: obs_sqlite_utils.py cases 1 to 4 and sqlite_utils/db.py, SQLite 3.46.1 and 3.55.0, sqlite-utils 4.4]
- Its rename runs under `PRAGMA legacy_alter_table=ON`, restored afterwards, because views naming the table would otherwise make it fail. [source: sqlite-utils-api] [observed: obs_sqlite_utils.py transform_sql output, SQLite 3.46.1 and 3.55.0, sqlite-utils 4.4]

## Where this project departs from the subject

`src/whatshisname/storage/` follows In combination, but with `transactional_ddl=True`, so that all revisions of a run are one database transaction instead of one each ([Storage](../storage.md), Making the database). pytest-alembic is not used ([Storage](../storage.md), Making the database).

## Not covered

- Migrating while other connections read or write: every run used one
  connection.
- Downgrades, Alembic's offline `--sql` mode, `copy_from` and
  `partial_reordering`: not observed.
- Whether the deferred-violation behaviour of cases D and D3 is documented
  anywhere beyond the one-sentence caution in the `defer_foreign_keys`
  pragma. [unverified] SQLite's source for the deferred-constraint counter
  would settle it.
- Triggers rebuilt with a table; the stale expression index problem of
  complex defaults.
- Testing outside Alembic: the yoyo and sqlite-utils pages read have no
  section on testing migrations. pytest-alembic was read, not run.
- The combination above with concurrent application connections during a
  migration, and the cost of `BEGIN IMMEDIATE` for reads: not observed.
- What yoyo 9.0.0 altered since 8.2.0: only its SQLite backend was read.
