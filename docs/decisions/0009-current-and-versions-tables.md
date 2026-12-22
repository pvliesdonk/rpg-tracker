# 0009. Each kind of record has a current table and a versions table, beside one change table numbered in commit order

- Status: Accepted
- Date: 22 December 2026
- Decided by: the owner, in the conversation that researched issue [#390](https://github.com/pvliesdonk/whatshisname/issues/390): agreeing to Q1 on 21 December 2026 ("Q1-q7 agreed", [round 1](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7928847083)), to Q8, Q9, Q10 and Q13 on 22 December 2026 ("Apart from q15 all agreed", [round 2](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7939589448)) and to Q26 the same day ("Q26 agreed", [round 5](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7941657730)); then approving the verdict on 22 December 2026, after [#396](https://github.com/pvliesdonk/whatshisname/pull/396) merged ("Q27 was agreed. Lets do this", [comment](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7947328366)); recorded by the agent

## Context

Decision [0006](0006-one-change-log.md) has every write record one change in the history, in the same database transaction, numbered in commit order, and left it to the domain model to design what a change holds. Decision [0007](0007-sqlite.md) chose SQLite and left out how the tables are laid out and how earlier versions sit beside the current state, to be designed with the first feature of Capture at the table that stores something. On 21 December 2026 the roadmap moved that question to research issue #390, in Storage and the API, to be answered once for the whole domain model.

The [model page](../superpowers/specs/2026-12-19-domain-model.md), section 7, asks storage to keep every earlier version for good, to give changes one order, and to hold four rules itself: one entry per journal and session, one member per user per campaign, an entity played by at most one member at a time, and nothing pointing across campaigns.

The evidence is in four references, read on 21 and 22 December 2026:

- [rules between and inside tables](../design/reference/sqlite-constraints.md);
- [changing the schema over time](../design/reference/sqlite-schema-migrations.md);
- [keeping every earlier version of a row](../design/reference/keeping-earlier-versions.md);
- [commit order and sequence numbers](../design/reference/database-commit-order.md).

The [storage design](../superpowers/specs/2026-12-22-storage-design.md), sections 2 to 5, holds the tables and the write path in full.

## Options considered

The summaries below are the record writer's, from the design page and the round comments on #390.

- **Where the current state sits** (Q8).
  - *Versions only, with a view of the latest version as the current state.* A view took writes through INSTEAD OF triggers in the observations. But "views may not be indexed", a key to a versions table's id alone was a "foreign key mismatch", and a partial index that picks each thing's latest version needs a subquery, which SQLite prohibits. The four rules would have no declared constraint to hold them.
  - *A current table beside a versions table.* Declared constraints hold the rules on the current table, which has one row per thing. The current state is stored twice, and something has to keep the copies in step.
- **What writes the versions** (Q9).
  - *Triggers on the current tables.* They would record a migration's rewrites as changes, and cannot know the user who made a change.
  - *The write path*, which decision 0006 already makes the only way to write.
- **How changes are numbered** (Q1, Q8).
  - *One run per history, or one for the notebook.* The model page left this open.
  - *`AUTOINCREMENT` or a plain `INTEGER PRIMARY KEY`.* Alembic's batch rebuild dropped AUTOINCREMENT and its high-water mark, and kept a plain `INTEGER PRIMARY KEY`'s next number. Changes are never deleted, so the next number is always one past the largest.
- **How campaigns are kept apart** (Q10). Composite foreign keys that carry the campaign id refused every cross-campaign write tried, as long as the campaign id is `NOT NULL` and foreign keys are on. Triggers that compare campaigns held the rule only on the statements and tables they were written for: one written for inserts let an update of an entry's session leave the entry pointing into another campaign.

## Decision

- **Two tables for each kind of record.** Each kind of record the model records has a current table, with one row for each thing that exists now, and a versions table with the same columns, plus the number of the change that made the version and whether that change removed the thing. A version is the whole thing as the change left it. A picture's bytes, which are written once and never changed, are the one kind with no versions table (decision [0012](0012-pictures-in-the-database.md)). Containers with nothing recorded on them (the notebook, a journal, the purse, a roster, a history) get no table. A test holds each current table's columns equal to its versions table's.
- **The write path writes both.** Every write is one database transaction that adds the change, then writes each touched thing's current row and its version under the change's number. No trigger writes a version, and nothing else writes a table of record.
- **One change table, one numbering.** Changes are numbered in one run for the whole notebook, in commit order, by an `INTEGER PRIMARY KEY` without AUTOINCREMENT. A campaign's history has gaps in its numbers: they are positions, not counts.
- **Each change belongs to one history.** A change belongs to the history of the campaign it is about, including the change that makes the campaign, its lists and its roster. The notebook's own history holds only changes about no campaign, such as a user first seen. A composite key from each version to its change lets the database hold that a campaign's history is complete and holds nothing of another campaign's.
- **The database keeps campaigns apart.** Every campaign-owned table carries a `NOT NULL` campaign id, and every foreign key between campaign-owned tables includes it. The model stays normalised: the repeated id is a storage device the database holds consistent.
- **Strict tables, and nothing deleted by the way.** Every table is `STRICT`, and every `CHECK` has a name, since Alembic's batch mode drops unnamed ones when it rebuilds a table. Nothing uses `ON DELETE CASCADE` or `INSERT OR REPLACE`, which both delete rows nobody removed.

The table and column names, and the keys and indexes that carry these rules out, are the design page's, not part of this decision. Its section 15 lists what the agent filled in without asking the owner, among them `is_present` on `mark`, the partial unique indexes and the unique declarations that make the composite keys possible.

## Consequences

The reasoning below is the record writer's.

- **Decision 0006 stands, refined.** This record designs what that decision left to the model: what a change holds (its history, its user or none, its moment and its number) and where the versions sit. Its consequence that a restore rewinds the numbering is answered by the generation of decision [0014](0014-backups-and-restores.md), which decision [0011](0011-database-access.md) also renews after a stop that was not clean.
- **Decision 0007's layout is decided here**, by #390, rather than by the first feature of Capture at the table that stores something, as that record first said; its sentence is reworded to point here. Its decision is unchanged.
- **The current state is stored twice.** The model page's sentence that the present state "is no second fact" stays true of the model. The write path keeps the copy in step, and no constraint compares a current row with its latest version.
- **Each product milestone adds its own tables by following this layout**, each with its versions table, and every migration reshapes both (decision 0011).
- **Some rules stay with the write path**, because a `CHECK` cannot read another table: that no coin kind goes below nothing, that an entity's parents form no cycle, and that a mention names an entity of the same campaign.
- **Storage refuses to remove what something names.** With no `CASCADE`, a session that an entry, a transaction, a done or a mark held still names cannot be removed, which is how storage holds the "nothing names it" of taking back a session started by mistake (Q4).
- **Revisit** if a rule the model asks storage to hold cannot be declared on the current tables, or under decision 0006's own revisit clause.
