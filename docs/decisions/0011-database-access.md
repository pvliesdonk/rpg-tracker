# 0011. The server reaches SQLite through SQLAlchemy Core and Alembic, synchronously, in WAL mode

- Status: Accepted
- Date: 22 December 2026
- Decided by: the owner, in the conversation that researched issue [#390](https://github.com/pvliesdonk/whatshisname/issues/390): agreeing to Q14 on 22 December 2026 ("Apart from q15 all agreed", [round 2](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7939589448)) and to Q19 the same day ("All accepted.", [round 3](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7941366332)); then approving the verdict on 22 December 2026, after [#396](https://github.com/pvliesdonk/whatshisname/pull/396) merged ("Q27 was agreed. Lets do this", [comment](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7947328366)), which agrees to Q27 as well; recorded by the agent

## Context

Decision [0007](0007-sqlite.md) keeps the notebook's data in one SQLite file with the server as its only writer, and decision [0006](0006-one-change-log.md) makes every write one database transaction that records its change. The server is FastAPI (decision [0001](0001-stack.md)) in one process (decision [0003](0003-single-server-process.md)). What remained open was the library between the two, how the schema changes over time, and how durable a commit is.

One durability question came from the design page itself. A restore puts back a copy whose change numbers are then handed out again, so a single-row table holds a random value, the generation, which a device's position includes and which every restore renews (decision [0014](0014-backups-and-restores.md)). Q27 asked whether a power loss calls for the same.

The evidence is in four references, read on 21 and 22 December 2026:

- [how a FastAPI server in Python talks to SQLite](../design/reference/python-sqlite-access.md);
- [changing the schema over time, and the Python migration tools](../design/reference/sqlite-schema-migrations.md);
- [when pictures in an SQLite database become slow](../design/reference/sqlite-pictures-at-scale.md), for `synchronous`;
- [copying, restoring and checking a database while the server runs](../design/reference/sqlite-backup-and-blobs.md).

The [storage design](../superpowers/specs/2026-12-22-storage-design.md), sections 6 and 7, holds the details.

## Options considered

The summaries below are the record writer's, from the design page, the round comments on #390 and the references.

- **The library** (Q14).
  - *Python's `sqlite3` alone.* No dependency, but every table, migration and connection setting written by hand.
  - *SQLAlchemy 2.1 Core.* Tables declared once, which Alembic reads; connection settings and `BEGIN IMMEDIATE` set in engine events.
  - *SQLModel*, which FastAPI's tutorial uses. It "is built on top of SQLAlchemy and Pydantic", is still numbered 0.0.x, and changed how it handles moments in a breaking release (0.0.45).
  - *Async, through aiosqlite.* SQLAlchemy: it "does not actually use non-blocking IO, as SQLite databases are not socket-based". FastAPI runs a synchronous route in its thread pool.
- **Migrations** (Q14). Alembic; yoyo-migrations, whose own connection had foreign keys off and whose last release is from August 2024; numbered SQL files recorded in `user_version`, where `executescript` first commits whatever is pending; and sqlite-utils' `transform`, which "does not automatically upgrade indexes, views or triggers". Alembic's SQLite defaults left a revision half applied in the observations; one setup, below, left nothing behind.
- **Durability** (Q19). In WAL mode, `synchronous = FULL` makes every commit durable, but small writes stalled for 4 to 6 seconds while any large copy ran. Under `NORMAL` they did not: during a one-step backup none waited more than 0.14 s, on SQLite 3.46.1 and 3.55.0. sqlite.org: WAL with `NORMAL` "is safe from corruption", and a commit "might roll back following a power loss or system crash"; a crash of the server process alone loses nothing.
- **A stop that was not clean** (Q27). Under `NORMAL`, a power loss may roll back commits whose changes the streams already sent, and their numbers would then name other changes. Left alone, a device would hold a number that silently names a different change. The agent proposed a marker that makes the next start-up renew the generation.

## Decision

- **SQLAlchemy 2.1 Core and Alembic, synchronous.** Tables are declared once in SQLAlchemy Core. No SQLModel, and no async.
- **One engine factory owns every connection setting**, and a test pins each: `PRAGMA foreign_keys = ON` on every connection, set outside any database transaction, where it takes effect; WAL; `synchronous = NORMAL`; a busy timeout.
- **A write engine and a read engine.** The write engine's database transactions begin with `BEGIN IMMEDIATE`; the read engine's do not, so reads do not queue behind the writer.
- **The server refuses to start** when `PRAGMA foreign_keys` reads 0 on a connection from either engine.
- **Every migration is an Alembic revision written by hand**, which reshapes the current tables and their versions tables together in one database transaction. The migration engine differs from the application's only in turning foreign keys off when it connects. Its `begin` hook sends `BEGIN IMMEDIATE`, and a hook on each applied revision runs `PRAGMA foreign_key_check` inside that database transaction and raises on any row, which rolls the revision back. Every constraint is named through a naming convention on SQLAlchemy's metadata.
- **A stop that was not clean renews the generation** (Q27). A single-row marker in the database says the server is running. At start-up, if the marker is set, the server writes a new generation before it serves anything, then sets the marker; a clean stop clears it. The marker's writes use `synchronous = FULL` on the connection that makes them.

## Consequences

The reasoning below is the record writer's.

- **A write waits up to the busy timeout, then fails.** Decision 0007 said only that a write waits for the one before it, and is reworded to point here: the reference found that it waits only as long as the busy timeout. Once `BEGIN IMMEDIATE` succeeds, SQLite "guarantees that no subsequent operations on the same database through the next COMMIT will return SQLITE_BUSY".
- **`BEGIN IMMEDIATE` rests on a legacy mode.** It uses the legacy way Python's `sqlite3` controls database transactions, which SQLAlchemy says Python 3.16 removes. The test that pins it fails when that happens.
- **A power loss costs devices a reload**, never a different change under a number they saw: a crash of the process loses nothing, and after a power loss the new generation tells every device to start over.
- **One step is unverified.** That a `FULL` commit in WAL mode also makes every earlier `NORMAL` commit durable is the agent's reading of sqlite.org's description of `synchronous`, unverified until the feature that builds the marker observes it.
- **Each revision is tested** by migrating to just before it, writing chosen rows and migrating one step, and `alembic check` fails when a declared table and the database disagree: the check Storage and the API's acceptance asks for (design page, section 7).
- **Revisit** if the feature that builds the marker finds that a `FULL` commit does not make the earlier commits durable, if Python removes the legacy mode with no other way to begin `IMMEDIATE`, or if the notebook needs more than one server process (decision 0003).
