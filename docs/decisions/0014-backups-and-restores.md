# 0014. A backup is one step of SQLite's online backup API, and every restore writes a new generation

- Status: Accepted
- Date: 22 December 2026
- Decided by: the owner, in the conversation that researched issue [#390](https://github.com/pvliesdonk/whatshisname/issues/390): agreeing to Q16 on 22 December 2026 ("Apart from q15 all agreed", [round 2](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7939589448)); then approving the verdict on 22 December 2026, after [#396](https://github.com/pvliesdonk/whatshisname/pull/396) merged ("Q27 was agreed. Lets do this", [comment](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7947328366)); and asking for this record the same day, in the conversation that orchestrated [#404](https://github.com/pvliesdonk/whatshisname/pull/404) (Q29, "Yes to the questions"); recorded by the agent

## Context

Decision [0007](0007-sqlite.md) has backups copy the database file while the server runs. Decision [0006](0006-one-change-log.md) found that a restored backup carries the history's numbering as it stood, so a device's position in the history needs a part that changes on restore; numbers handed out after the backup are handed out again for other changes. Pictures are in the same file (decision [0012](0012-pictures-in-the-database.md)), and so are login sessions (the [storage design](../superpowers/specs/2026-12-22-storage-design.md), section 11).

The evidence is in two references, read on 21 and 22 December 2026:

- [copying, restoring and checking an SQLite database while the server runs](../design/reference/sqlite-backup-and-blobs.md);
- [when pictures in an SQLite database become slow](../design/reference/sqlite-pictures-at-scale.md), for small writes during a copy.

The design page, section 10, holds the details.

## Options considered

The summaries below are the record writer's, from the design page and the references.

- **How a backup is taken** (Q16, which allowed the first two).
  - *One step of the online backup API.* The copy is "a bit-wise identical copy of the source database as it was when the copying commenced", and writers go on meanwhile. With the writer at `synchronous = NORMAL` (decision [0011](0011-database-access.md)), small writes never waited more than 0.14 s during it, on SQLite 3.46.1 and 3.55.0.
  - *`VACUUM INTO`.* A consistent copy as well, but single writes waited 3 to 7 seconds during it, even at `NORMAL`.
  - *The backup API in many steps.* A write from another connection between two steps restarts it, and "If the backup process is restarted frequently enough it may never run to completion".
  - *Copying the file.* A copy taken while a database transaction is in progress can hold "some old and some new content, and thus be corrupt", and the `-wal` file "is part of the persistent state of the database".
- **How a restore is done.**
  - *A command run with the server stopped*, which puts the copy in place. A `-wal` and `-shm` left beside the file were replayed over the restored copy and silently mixed two databases, which still passed `integrity_check`, so the command deletes them.
  - *Through the backup API into the live database.* It worked with another connection open, which then read the restored rows; the server would have to recognise the restore while it runs.
- **How a restored copy is told from the original.** Nothing inside the file does: a random value in a table, `application_id` and `user_version` all came back unchanged after a restore, since the copy is bit for bit. So the restore itself has to write something new.

## Decision

- **A backup** is one step of SQLite's online backup API, from a connection opened for it, while the server runs.
- **A restore** is a notebook command run with the server stopped. It puts the copy in place, deletes any `-wal` and `-shm` beside it, writes a new generation and ends every login session.
- **The generation** is a random 16-byte value in a single-row table, written when the database is made, by every restore, and at a start-up after a stop that was not clean (decision 0011, Q27). A device's position in the history includes it, so a position from before a restore is recognised. How a position looks is research issue [#391](https://github.com/pvliesdonk/whatshisname/issues/391)'s.
- **A restore by hand**, bypassing the command, is not noticed, and the README says so.

## Consequences

The reasoning below is the record writer's.

- **Decision 0006's restore question is answered.** The generation is the part of a position that changes on restore; that record's consequence is reworded to name this one. What an open device does once its position is from before a restore stays with the milestone that refines it (the roadmap).
- **One copy holds everything that matters**: the rows, the pictures and the login sessions, at one moment. A backup grows with the pictures, as decision 0012 measured.
- **While a backup runs, the database's journal keeps every commit made meanwhile** and is checkpointed once the backup ends.
- **A restore needs the server stopped**, and ends every login session, so every user logs in again.
- **The README describes the hand restore's risk** once the command is built, since a copy put in place by hand keeps the old generation.
- **Revisit** if the group needs copies more recent than the last backup, such as continuous replication, or a restore while the server runs.
