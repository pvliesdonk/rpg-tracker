---
type: Reference
title: "Rules between and inside tables in SQLite: foreign keys, UNIQUE, CHECK, triggers"
description: How SQLite holds rules between and inside tables, what Python's sqlite3 raises when one is broken, and which of these mechanisms held or leaked each of four rules of the domain model when tried in the current image and the one chosen for #390.
subject_version: "SQLite 3.46.1 in python:3.15-slim (Python 3.15.1) and SQLite 3.55.0 in uv's managed Python 3.15.3 (ghcr.io/astral-sh/uv:0.13.17-trixie-slim), observed; SQLite 3.53.1 (Python 3.15.2), observed for contrast; sqlite.org documentation at SQLite 3.55.0 and the Python 3.15.3 documentation, read 21 December 2026"
valid_for: "SQLite 3.46.1 (python:3.15-slim) and 3.55.0 (uv's managed Python 3.15.3), and the 3.x line between; Python 3.15"
generated:
  by: process:researching-references
  at: 2026-12-22T08:29:05+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:29:05+01:00
status: stable
sources:
  - id: sqlite-fk
    title: SQLite, "SQLite Foreign Key Support"
    resource: https://www.sqlite.org/foreignkeys.html
    accessed: 2026-12-21
  - id: sqlite-create
    title: SQLite, "CREATE TABLE" (§3.5 to §4.1)
    resource: https://www.sqlite.org/lang_createtable.html
    accessed: 2026-12-21
  - id: sqlite-partial
    title: SQLite, "Partial Indexes"
    resource: https://www.sqlite.org/partialindex.html
    accessed: 2026-12-21
  - id: sqlite-trigger
    title: SQLite, "CREATE TRIGGER"
    resource: https://www.sqlite.org/lang_createtrigger.html
    accessed: 2026-12-21
  - id: sqlite-view
    title: SQLite, "CREATE VIEW"
    resource: https://www.sqlite.org/lang_createview.html
    accessed: 2026-12-21
  - id: sqlite-conflict
    title: SQLite, "The ON CONFLICT Clause"
    resource: https://www.sqlite.org/lang_conflict.html
    accessed: 2026-12-21
  - id: sqlite-upsert
    title: SQLite, "UPSERT"
    resource: https://www.sqlite.org/lang_upsert.html
    accessed: 2026-12-21
  - id: sqlite-returning
    title: SQLite, "The RETURNING Clause"
    resource: https://www.sqlite.org/lang_returning.html
    accessed: 2026-12-21
  - id: sqlite-gencol
    title: SQLite, "Generated Columns"
    resource: https://www.sqlite.org/gencol.html
    accessed: 2026-12-21
  - id: sqlite-worowid
    title: SQLite, "Clustered Indexes and the WITHOUT ROWID Optimization"
    resource: https://www.sqlite.org/withoutrowid.html
    accessed: 2026-12-21
  - id: sqlite-determ
    title: SQLite, "Deterministic SQL Functions"
    resource: https://www.sqlite.org/deterministic.html
    accessed: 2026-12-21
  - id: sqlite-nulls
    title: SQLite, "NULL Handling in SQLite Versus Other Database Engines"
    resource: https://www.sqlite.org/nulls.html
    accessed: 2026-12-21
  - id: sqlite-pragma
    title: SQLite, "Pragma statements" (foreign_keys, foreign_key_check, defer_foreign_keys, legacy_alter_table, ignore_check_constraints)
    resource: https://www.sqlite.org/pragma.html
    accessed: 2026-12-21
  - id: sqlite-alter
    title: SQLite, "ALTER TABLE"
    resource: https://www.sqlite.org/lang_altertable.html
    accessed: 2026-12-21
  - id: sqlite-changes
    title: SQLite, "Release History" (3.47.0 to 3.55.0)
    resource: https://www.sqlite.org/changes.html
    accessed: 2026-12-21
  - id: py-sqlite3
    title: Python 3.15.3 documentation, sqlite3 (exceptions; autocommit)
    resource: https://docs.python.org/3.15/library/sqlite3.html
    accessed: 2026-12-21
---

# Rules between and inside tables in SQLite: foreign keys, UNIQUE, CHECK, triggers

Decision 0007 left "how SQLite enforces links between tables" to a reference
page, and section 7 of the domain model asks storage to hold four rules
itself. This page records how SQLite's constraints, triggers and views
behave, which of them held or leaked each rule when tried, and what
Python's `sqlite3` raises. What the notebook does with this is research
issue #390's to say, not this page's.

The documentation describes SQLite 3.55.0. Every observation ran on three
builds: the current image (`python:3.15-slim`: Python 3.15.1, SQLite 3.46.1);
the image the owner chose for #390 (uv's managed Python 3.15.3 in
`ghcr.io/astral-sh/uv:0.13.17-trixie-slim`, SQLite 3.55.0); and, for
contrast, Python 3.15.2 with SQLite 3.53.1. A marker naming all three means
all three gave the same result; where they differ, the claim says how. The scripts are
in the working notes on issue #390, not in this repository.

## Scope

- Covers: foreign keys (turning them on, composite keys carrying a campaign
  id, actions, deferral, schema changes); UNIQUE, PRIMARY KEY and partial
  unique indexes; CHECK; triggers with `RAISE()`; writing through a view;
  generated columns; WITHOUT ROWID; the exception for each violation.
- Does not cover: how strictly SQLite types values (STRICT tables) and text
  search that ignores case and accents, which decision 0007 gives pages of
  their own; SQLite's single writer and Python's database-transaction
  control, which are in [database-commit-order.md](database-commit-order.md);
  layouts for earlier versions, which are in
  [keeping-earlier-versions.md](keeping-earlier-versions.md).
- Depended on by: `src/whatshisname/storage/engines.py`, on turning foreign
  keys on, and `tables.py` beside it, on what a key may point at. Informed
  research issue #390.

## Claims

### Turning foreign keys on

- "Foreign key constraints are disabled by default (for backwards
  compatibility), so must be enabled separately for each database
  connection." [source: sqlite-fk] (§2)
- `PRAGMA foreign_keys` "is a no-op within a transaction"; inside a
  multi-statement database transaction, "Attempting to do so does not return
  an error; it simply has no effect." [source: sqlite-pragma] [source: sqlite-fk] (§2)
- All three builds start a connection at `foreign_keys = 0`, the setting is not
  kept in the file (a second connection to the same file reads 0), and
  setting it inside `BEGIN` raises nothing and leaves it at 0.
  [observed: `fk_pragma.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Python's `autocommit=False` means "sqlite3 ensures a transaction is always
  open"; the default is still `LEGACY_TRANSACTION_CONTROL`. [source: py-sqlite3]
- So under `autocommit=False` a connection is already in a database
  transaction when it opens, and `PRAGMA foreign_keys=ON` sent then reads
  back 0 with no error. Under `autocommit=True`, and under the legacy default
  before the first INSERT, it reads back 1; under the legacy default after an
  INSERT has opened an implicit database transaction, the pragma is ignored
  until `commit()`. [observed: `fk_pragma.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### What a foreign key checks

- A foreign key "is satisfied if for each row in the child table either one
  or more of the child key columns are NULL, or there exists a row in the
  parent table" with equal values; every key acts "as if MATCH SIMPLE were
  specified". [source: sqlite-fk] (§1, §6)
- The parent key must be the parent's primary key or "collectively subject to
  a UNIQUE constraint or have a UNIQUE index" with the parent's collation, on
  exactly those columns, and "must be a named column or columns in the parent
  table, not the rowid". [source: sqlite-fk] (§1, §3)
- A wrong parent key is found only when rows are written: such errors "prevent
  the application from preparing SQL statements that modify the content of
  the child or parent tables", usually as "foreign key mismatch".
  [source: sqlite-fk] (§3)
- One mismatched foreign key failed inserts into its child, deletes from its
  parent, inserts into its parent while foreign keys were deferred, and
  `PRAGMA foreign_key_check` itself, all with `OperationalError`; a plain
  insert into the parent passed. [observed: `fk_basics.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A key to a table that does not exist can be declared, and then every insert
  into the child fails with "no such table", one whose key is NULL too.
  [observed: `missing_parent.py`, for #446, SQLite 3.55.0]
- A view cannot be a parent: a child declared `REFERENCES` a view failed its
  first insert with "foreign key mismatch". [observed: `view_instead.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `PRAGMA foreign_key_check` returns one row per violating child row: child
  table, rowid (NULL for a WITHOUT ROWID child), parent table and the
  constraint's index. [source: sqlite-pragma]
- A row left orphaned while foreign keys were off stays until something sets
  its child key: with foreign keys back on, an UPDATE of its other columns
  passed, and an UPDATE setting the child key to its own value failed.
  [observed: `fk_basics.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Composite foreign keys that carry the campaign id

- "Parent and child keys must have the same cardinality", and if any child
  key column is NULL "there is no requirement for a corresponding row in the
  parent table." [source: sqlite-fk] (§4.1)
- With `UNIQUE(campaign_id, id)` on list, session and entity, and children
  referencing `(campaign_id, list_id)`, `(campaign_id, parent_id)`,
  `(campaign_id, entity_id)` and `(campaign_id, session_id)`: an entity on
  another campaign's list, an entity whose parent is in another campaign, and
  an entry whose entity and session are in different campaigns were all
  refused, the last whichever campaign id the entry carried. A NULL
  `parent_id` passed. [observed: `campaign_fk.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Without `NOT NULL` on the child's `campaign_id`, a row with
  `campaign_id` NULL passed even when it named a list that does not exist,
  and `foreign_key_check` reported nothing. [observed: `campaign_fk.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Moving a parent to another campaign (`UPDATE list SET campaign_id`) was
  refused while children pointed at it; with `ON UPDATE CASCADE` on the
  child's key, the child's `campaign_id` followed instead.
  [observed: `campaign_fk.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A parent key made unique only by `CREATE UNIQUE INDEX` is a documented
  loophole: drop the index and then the parent table, "no error will be
  reported", and child rows may point at nothing. [source: sqlite-fk] (§5)
  Observed: after `DROP INDEX`, child inserts failed with "foreign key
  mismatch", `DROP TABLE` of the parent then succeeded, the child row
  stayed, and `foreign_key_check` listed it. [observed: `campaign_fk.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- With foreign keys off, a cross-campaign row went in and only
  `foreign_key_check` found it afterwards. [observed: `campaign_fk.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Actions and deferral

- Actions are NO ACTION (the default), RESTRICT, SET NULL, SET DEFAULT and
  CASCADE; RESTRICT acts "as soon as the row is updated or deleted", even on
  a deferred constraint. [source: sqlite-fk] (§4.3)
- A deferred constraint is checked at COMMIT, and outside an explicit
  database transaction "deferred constraints behave the same as immediate
  constraints". [source: sqlite-fk] (§4.2)
- A constraint is deferred or immediate for good: SQLite has "No support for
  switching constraints between deferred and immediate mode" except
  `PRAGMA defer_foreign_keys`, which defers all of them until the outermost
  COMMIT and "is automatically switched off at each COMMIT or ROLLBACK".
  [source: sqlite-fk] (§4.2, §6) [source: sqlite-pragma]
- Observed: CASCADE and SET NULL acted; a COMMIT with a deferred violation
  raised and left the database transaction open, so inserting the missing
  parent and committing again succeeded; a deferred RESTRICT failed at the
  DELETE itself. [observed: `fk_basics.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A deferred composite key of a table to itself, from
  `(campaign_id, list_id, parent_id)` to `(campaign_id, list_id, id)`: moving
  a parent to another list and then its child, in one database transaction,
  committed; moving the parent alone failed at the COMMIT, and SQLAlchemy
  rolled it back. [observed: for #451, SQLite 3.55.0, SQLAlchemy 2.1.10]
  [pins: tests/storage/test_entities.py::test_a_parent_is_in_the_same_list_once_the_change_is_whole]
- Rows deleted by a CASCADE fired the child table's AFTER DELETE trigger.
  [observed: `triggers.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `INSERT OR REPLACE` of a parent row that already existed deleted every
  child row under `ON DELETE CASCADE`, with `recursive_triggers` off.
  [observed: `alter_rebuild.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### UNIQUE, PRIMARY KEY and NULL

- "For the purposes of UNIQUE constraints, NULL values are considered
  distinct from all other values, including other NULLs", and a UNIQUE table
  constraint "must contain only column names". [source: sqlite-create] (§3.6)
  [source: sqlite-nulls]
- Rowid tables allow NULL in most PRIMARY KEY columns, for compatibility;
  WITHOUT ROWID tables enforce NOT NULL on every primary-key column.
  [source: sqlite-create] (§3.5) [source: sqlite-worowid] (§2)
- `PRIMARY KEY(journal_id, session_id)` on a rowid table accepted
  `(NULL, 1)` twice; the same key with `NOT NULL` columns, or on a WITHOUT
  ROWID table, refused it. A true duplicate was refused on both.
  [observed: `unique.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `UNIQUE(campaign_id, user_id)` with `user_id` nullable accepted any
  number of members without a user in a campaign, and refused a second
  member for one user in one campaign, including by linking an unlinked
  member to that user. [observed: `unique.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Partial unique indexes

- A partial index carries a WHERE clause; with UNIQUE, "SQLite requires every
  entry in the index to be unique", which enforces "uniqueness across some
  subset of the rows in a table". [source: sqlite-partial] (§2, §2.1)
- "The WHERE clause may not contain subqueries, references to other tables,
  non-deterministic functions, or bound parameters." [source: sqlite-partial] (§2)
  Each of the four was refused with an `OperationalError`, three naming the
  prohibition and the other table as "no such column".
  [observed: `unique.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `CREATE UNIQUE INDEX ... ON character(entity_id) WHERE ended IS NULL`
  refused a second current character for one entity, accepted one once the
  first was ended, accepted any number of ended ones, and refused an UPDATE
  that set an ended row's `ended` back to NULL while another was current.
  [observed: `unique.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- UPSERT counts "a unique index" as a uniqueness constraint, and "does not
  intervene for failed NOT NULL, CHECK, or foreign key constraints or for
  constraints that are implemented using triggers." [source: sqlite-upsert]
- An UPSERT against a partial unique index worked only when its conflict
  target repeated the index's WHERE; `ON CONFLICT(entity_id)` alone failed
  with "ON CONFLICT clause does not match any PRIMARY KEY or UNIQUE
  constraint". [observed: `unique.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### CHECK constraints

- A CHECK fails when its value is zero; "If the CHECK expression evaluates to
  NULL, or any other non-zero value, it is not a constraint violation", and
  "The expression of a CHECK constraint may not contain a subquery."
  [source: sqlite-create] (§3.7)
- CHECK constraints "are only verified when the table is written, not when it
  is read", and `PRAGMA ignore_check_constraints=ON` turns them off; their
  conflict algorithm "is always ABORT". [source: sqlite-create] (§3.7, §4.1)
- Non-deterministic functions are not allowed in CHECK constraints, partial
  index clauses, expression indexes and generated columns, but for CHECK
  "that restriction is not actually enforced". [source: sqlite-determ] (§2, §2.1)
- Observed: a subquery and a column of another table were refused,
  `random()` was accepted, and `datetime('now')` was accepted at CREATE
  TABLE and failed at the first INSERT. A row written under
  `ignore_check_constraints` was later reported by `PRAGMA integrity_check`.
  [observed: `check_gencol.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Triggers and RAISE()

- SQLite has "only FOR EACH ROW triggers"; the WHEN clause and the body read
  `NEW` and `OLD`. [source: sqlite-trigger] (§2)
- `RAISE(ROLLBACK|ABORT|FAIL, ...)` performs that conflict processing and
  returns `SQLITE_CONSTRAINT` "along with the specified error message"; the
  message may be an expression "Beginning with version 3.47.0".
  [source: sqlite-trigger] (§6) [source: sqlite-changes] (3.47.0)
- 3.46.1 refused `RAISE(ABORT, 'negative: ' || NEW.n)` as a syntax error;
  3.53.1 and 3.55.0 accepted it and raised "negative: -4". [observed: `triggers.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- In a four-row INSERT failing at row 3, after one earlier statement in the
  same database transaction: ABORT kept no rows, FAIL kept rows 1 and 2,
  ROLLBACK also undid the earlier statement and ended the database
  transaction, as the conflict page describes. [source: sqlite-conflict] [observed: `triggers.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A `BEFORE INSERT ON entry` trigger whose WHEN compares the campaign of the
  entry's entity and session with subqueries refused a cross-campaign entry.
  An UPDATE of the entry's session and an UPDATE of the session's
  `campaign_id` both passed it and left a crossing entry; a `BEFORE UPDATE
  OF campaign_id ON session` trigger then refused the second.
  [observed: `triggers.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- An ON CONFLICT clause on the statement that fires a trigger overrides the
  ones inside it. [source: sqlite-trigger] (§2) `INSERT OR IGNORE` through
  a view silently dropped a row whose trigger body hit a primary key.
  [observed: `view_instead.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A trigger is dropped with its table, but not with a table its body names.
  [source: sqlite-trigger] (§2)
- What runs no trigger: the implicit DELETE of `DROP TABLE` "does not cause
  any SQL triggers to fire" [source: sqlite-fk] (§5); rows REPLACE deletes
  fire delete triggers "if and only if recursive triggers are enabled"
  [source: sqlite-conflict].
- `PRAGMA recursive_triggers` read 0 on all three builds; REPLACE removed a row
  without firing its delete trigger, and fired it once the pragma was on.
  [observed: `triggers.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- `recursive_triggers` is off by default, though "Recursive triggers may be
  turned on by default in future versions of SQLite"; no pragma on the page runs a trigger's rule over rows already
  stored, while `foreign_key_check` covers foreign keys.
  [source: sqlite-pragma]

### Writing through a view

- "Views are read-only in SQLite", but "in many cases you can use an
  INSTEAD OF trigger on the view"; with one, "No actual insert occurs.
  Instead, the statements contained within the trigger are run", and
  `sqlite3_changes()` does not count it. [source: sqlite-view] [source: sqlite-trigger] (§3)
- A view of each entity's latest row over a table of versions took INSERT,
  UPDATE and DELETE through INSTEAD OF triggers that each inserted a version
  row; the old rows stayed. This settles the point
  [keeping-earlier-versions.md](keeping-earlier-versions.md) marks
  unverified. [observed: `view_instead.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- What the caller saw: `rowcount` 0 and `lastrowid` unchanged for each,
  `total_changes` up by the trigger's one row; `RETURNING` on the INSERT
  returned the values given; an UPSERT was refused ("cannot UPSERT a view");
  without a trigger, "cannot modify no_trigger because it is a view".
  RETURNING gives values "as seen by the top-level DELETE, INSERT, or UPDATE
  statement". [source: sqlite-returning] A
  CHECK, foreign key or primary key broken inside the trigger body raised the
  same `IntegrityError` as a direct write. [observed: `view_instead.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- A rule over the versions table itself was refused each way tried: "views
  may not be indexed"; a key referencing `entity_version(entity_id)` alone
  was a "foreign key mismatch", that column not being unique; a partial index
  picking each entity's latest row needs a subquery, which is prohibited.
  [observed: `view_instead.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Generated columns and WITHOUT ROWID

- A generated column is computed from "other columns in the same row" with
  deterministic functions and no subqueries, cannot be written, may carry
  "NOT NULL, CHECK, and UNIQUE constraints, and foreign key constraints", and
  may not be in the PRIMARY KEY. [source: sqlite-gencol] (§1, §2.2, §2.3)
  A foreign key and a UNIQUE on generated columns were enforced, and the
  forbidden uses were refused.
  [observed: `check_gencol.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- WITHOUT ROWID "is an optimization. It provides no new capabilities"; such a
  table needs a PRIMARY KEY and refuses AUTOINCREMENT. [source: sqlite-worowid] (§2)
  A composite foreign key between two WITHOUT ROWID tables was enforced.
  [observed: `check_gencol.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### Foreign keys when a table's schema changes

- ALTER TABLE can rename a table, rename, add or drop a column; 3.53.0 added
  `ALTER COLUMN ... SET/DROP NOT NULL` and adding and removing CHECK
  constraints. [source: sqlite-alter] (§1, §6) [source: sqlite-changes] (3.53.0)
- 3.46.1 refused `ADD CONSTRAINT` and `ALTER COLUMN` as syntax errors.
  3.53.1 and 3.55.0 added and dropped a named CHECK, refused one an existing
  row broke, and refused `ADD CONSTRAINT` for UNIQUE and FOREIGN KEY. They
  differ on a row where the check gives NULL: 3.53.1 refused `CHECK (n > 0)`
  on a table holding `n` NULL, 3.55.0 added it, as CHECK's NULL rule says.
  The release history names no fix. [observed: `alter_constraints.py` and
  `alter_check_null.py` on SQLite 3.46.1, 3.53.1 and 3.55.0]
- An added column may have no PRIMARY KEY or UNIQUE, needs a NULL default if
  it has REFERENCES while foreign keys are on, and its CHECK is tested on
  existing rows since 3.37.0. [source: sqlite-alter] (§4) [source: sqlite-fk] (§5)
  Observed: "Cannot add a REFERENCES column with non-NULL default value".
  [observed: `fk_basics.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- DROP COLUMN fails when the column "is used in a foreign key constraint".
  [source: sqlite-alter] (§5) A column named by a table-level FOREIGN KEY was
  refused; a column with its own `REFERENCES` clause was dropped with it.
  [observed: `alter_rebuild.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Any other schema change is a table rebuild: foreign keys off, then a database
  transaction, a new table, a copy, `DROP TABLE X`, `ALTER TABLE new_X RENAME
  TO X`, recreating X's indexes, triggers and views, `PRAGMA
  foreign_key_check`, commit, foreign keys on. Renaming X first instead
  "might corrupt references to that table in triggers, views, and foreign key
  constraints". [source: sqlite-alter] (§8)
- Since 3.26.0, renaming a parent rewrites the children's `REFERENCES` in
  every case but one: `foreign_keys` off with `legacy_alter_table` on.
  [source: sqlite-alter] (§2) [source: sqlite-pragma] All four pairs behaved
  so. [observed: `alter_rebuild.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- With foreign keys on, `DROP TABLE` "performs an implicit DELETE" that "may
  invoke foreign key actions or constraint violations". [source: sqlite-fk] (§5)
- Observed: dropping a parent with `ON DELETE CASCADE` children deleted every
  child row, and with NO ACTION children the drop was refused. A rebuild whose
  `PRAGMA foreign_keys=OFF` came after BEGIN (so stayed 1) deleted the
  children the same way, and so did one under `defer_foreign_keys=ON`.
  [observed: `alter_rebuild.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- In the documented order the children kept their rows and their
  `REFERENCES` text, and the key held afterwards; the old table's partial
  index and trigger were gone. Renaming the old table first, with foreign
  keys off, rewrote the children to `REFERENCES "old_list"` and their next
  insert failed ("no such table: main.old_list"), unless
  `legacy_alter_table` was on.
  [observed: `alter_rebuild.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### What Python's sqlite3 raises

- `IntegrityError` is raised "when the relational integrity of the database
  is affected, e.g. a foreign key check fails"; `OperationalError` for errors
  "related to the database's operation"; each carries `sqlite_errorcode` and
  `sqlite_errorname` (Python 3.11 and later). [source: py-sqlite3]
- What each violation raised, on all three builds unless the row says otherwise
  [observed: `fk_basics.py`, `campaign_fk.py`, `unique.py`, `check_gencol.py`,
  `triggers.py`, `view_instead.py`, `alter_rebuild.py`, SQLite 3.46.1 and
  3.53.1 and 3.55.0; `alter_constraints.py` on 3.53.1 and 3.55.0]:

| Violation | Class | `sqlite_errorname` | Message |
| --- | --- | --- | --- |
| Foreign key, immediate or at COMMIT | `IntegrityError` | `SQLITE_CONSTRAINT_FOREIGNKEY` | "FOREIGN KEY constraint failed", naming nothing |
| RESTRICT action | `IntegrityError` | `SQLITE_CONSTRAINT_TRIGGER` | "FOREIGN KEY constraint failed" |
| Primary key | `IntegrityError` | `SQLITE_CONSTRAINT_PRIMARYKEY` | "UNIQUE constraint failed: entry.entity_id, entry.session_id" |
| UNIQUE or unique index | `IntegrityError` | `SQLITE_CONSTRAINT_UNIQUE` | the columns, or "index 'u2'" for an expression index; not a CONSTRAINT name |
| NOT NULL | `IntegrityError` | `SQLITE_CONSTRAINT_NOTNULL` | "NOT NULL constraint failed: entry_nn.journal_id" |
| CHECK | `IntegrityError` | `SQLITE_CONSTRAINT_CHECK` | the constraint's name, or its expression when unnamed |
| `RAISE(ABORT/FAIL/ROLLBACK, m)` | `IntegrityError` | `SQLITE_CONSTRAINT_TRIGGER` | `m` |
| `ADD CONSTRAINT ... CHECK` broken by an existing row (3.53.1, 3.55.0; a syntax error on 3.46.1) | `IntegrityError` | `SQLITE_CONSTRAINT` | "constraint failed" |
| Foreign key mismatch | `OperationalError` | `SQLITE_ERROR` | 'foreign key mismatch - "bad_child" referencing "parent"' |
| Writing a view without a trigger or a generated column; UPSERT on a view; a prohibited expression | `OperationalError` | `SQLITE_ERROR` | says which |

- ABORT, the default for every constraint, "backs out any changes made by
  the current SQL statement" and leaves the database transaction active.
  [source: sqlite-conflict] Inside `BEGIN`, the database transaction stayed
  open after `RAISE(ABORT)`, `RAISE(FAIL)`, a deferred violation at COMMIT
  and a mismatch, and was gone after `RAISE(ROLLBACK)`.
  [observed: `triggers.py`, `fk_basics.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

### The model's four rules, as tried

The observations above, sorted by the rules of the domain model's section 7.
Every verdict was reached on tables holding one row per thing; over a table
of versions read through a view, the previous section's refusals apply.

- One entry per journal and session: a primary key or UNIQUE on the pair
  held it; on a rowid table only with `NOT NULL` columns.
  [observed: `unique.py`, `campaign_fk.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- One member per user per campaign: `UNIQUE(campaign_id, user_id)` held it
  and let members without a user repeat. [observed: `unique.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- An entity played by at most one member at a time: a partial unique index
  over the current rows held it, including against reopening an ended row.
  [observed: `unique.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]
- Nothing pointing across campaigns: composite foreign keys carrying a
  `NOT NULL` campaign id held it for every insert and update tried, with
  foreign keys on and `UNIQUE(campaign_id, id)` declared in each parent;
  a NULL campaign id, foreign keys off, or a parent made unique by an
  external index leaked. Triggers held it only on the statements and tables
  they were written for. [observed: `campaign_fk.py`, `triggers.py`, SQLite 3.46.1, 3.53.1 and 3.55.0]

## Where this project departs from the subject

It does not ([Storage](../storage.md), The tables of the history).

## Not covered

- STRICT tables, type affinity in key comparisons and collations other than
  BINARY on parent keys.
- Releasing SAVEPOINTs with deferred violations (cited in sqlite-fk §4.2, not
  observed), `SQLITE_DBSTATUS_DEFERRED_FKS`, the trigger depth limit, TEMP
  triggers and attached databases.
- The cost of foreign-key checks, of child-key indexes and of triggers: no
  measurement taken.
- Whether an UPSERT's DO UPDATE or an ORM such as SQLAlchemy alters any of the
  behaviour above: not tried.
- Releases other than 3.46.1, 3.53.1 and 3.55.0. On 3.46.1, the current
  image, features of 3.47.0 and later (an expression in `RAISE()`,
  `ADD CONSTRAINT ... CHECK`) are absent.
