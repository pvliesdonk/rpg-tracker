# 0007. The notebook keeps its data in SQLite, in one file

- Status: Accepted
- Date: 19 December 2026
- Reworded: 20 December 2026: "the session" in which the owner decided became the conversation, since "session" is a term of the ontology. Proposed in [#325](https://github.com/pvliesdonk/rpg-tracker/pull/325), which closes #319 without naming this record; the owner's merge of it is the approval. The decision is unchanged
- Reworded: 22 December 2026, with the owner's approval in the conversation that orchestrated [#404](https://github.com/pvliesdonk/whatshisname/pull/404), answering Q28 ("Yes to the questions"). The decision's sentence on the layout names decision [0009](0009-current-and-versions-tables.md), which decides it, where it said the layout "is designed with the first feature of Capture at the table that stores something". The decision is unchanged
- Reworded: 22 December 2026, with the owner's approval in the conversation that orchestrated [#404](https://github.com/pvliesdonk/whatshisname/pull/404), answering Q28 ("Yes to the questions"). The consequence on backups says pictures sit in the file (decision [0012](0012-pictures-in-the-database.md)), where it said that was "open until Pictures". The decision is unchanged
- Reworded: 22 December 2026, with the owner's approval in the conversation that orchestrated [#404](https://github.com/pvliesdonk/whatshisname/pull/404), answering Q28 ("Yes to the questions"). The consequence "One writer at a time" says a write waits up to the busy timeout and then fails (decision [0011](0011-database-access.md)), where it said only "A write waits for the one before it". The decision is unchanged
- Decided by: the owner, on 19 December 2026, in the conversation that researched issue [#310](https://github.com/pvliesdonk/rpg-tracker/issues/310), answering the question "Shall the notebook store its data in SQLite?" with "Agreed to all"; recorded by the agent

## Context

Research issue #310 asked for the notebook's domain model and said "the choice of database follows from that, as a decision record". The model is in [`2026-12-19-domain-model.md`](../superpowers/specs/2026-12-19-domain-model.md); its section 7 lists what it asks of storage. Three of those demands bear on the choice:

- changes have one order, the order in which their writes were committed (decision [0006](0006-one-change-log.md));
- every earlier version of every thing stays available;
- data and pictures can be copied together, consistently, while the server runs.

The load, in the owner's words on 19 December 2026: "Suppose the instance runs a couple of campaigns in parallel and maybe two sessions (for different campaigns) could run in parallel, with multiple members using it for making a note during that session. That would not be continuous but every couple of minutes." And: "I don't run a public instance. I may be a dm that has a couple of groups playing with or without overlap in users. Maybe a small club with a couple of campaigns and dms in parallel".

The product spec (provisional) already names SQLite, in section 12, and decision [0003](0003-single-server-process.md) assumes it. Until now that was the spec's sketch, not a decision.

The evidence is in two references, both read on 19 December 2026:

- [commit order and sequence numbers](../design/reference/database-commit-order.md);
- [keeping every earlier version of a row](../design/reference/keeping-earlier-versions.md).

## Options considered

The reasoning below is the record writer's, not the owner's.

- **SQLite, one file in the data volume.**
  - Commit order comes by construction: "There can only be a single writer at a time", so a number given inside a write follows the order of commits. The reference marks this as an inference from the documentation, backed by its own observation: eight writing threads left 1,600 rows numbered without a gap, and a reader tailing six concurrent writers never saw one.
  - It keeps no earlier versions for us. The reference found no SQLite feature for it, which it marks as unverified, and Python's `sqlite3` exposes neither the session extension nor the pre-update hook.
  - A completed online backup is "a bit-wise identical copy of the source database as it was when the copying commenced", taken while the server runs.
  - Nothing runs beside the server: one image, one volume.
- **PostgreSQL, as a second service.**
  - A sequence does not follow commit order: "nextval and setval calls are never rolled back", and a database transaction can take a lower number and commit later. How PostgreSQL would number changes in commit order was not researched.
  - It keeps no earlier versions for us either: PostgreSQL 19 "does not currently support system time".
  - A group that hosts its own notebook would run, back up and upgrade a second service.

No other database was considered.

## Decision

The notebook keeps its domain data in SQLite, in one file in its data volume. The server process is its only writer.

How the tables are laid out, and how earlier versions sit beside the current state, is not part of this decision. Decision [0009](0009-current-and-versions-tables.md) decides it, for the whole domain model, from research issue #390.

## Consequences

- **One writer at a time.** A write waits for the one before it, up to the busy timeout, and then fails (decision [0011](0011-database-access.md)). The load above is, by the record writer's estimate, about one write every ten seconds. The reference's reader saw about 14,600 rows in five seconds from six writers; that run was built to check order, not speed, so it shows the margin and is no benchmark.
- **A second reason for one process.** Decision 0003 rested on live updates held in memory. SQLite's single writer now asks for one process as well.
- **Decision 0003 stands, with two lines reworded.** Its consequence on one group now names one operator's campaigns, and its revisit clause now names load. The owner was asked on 19 December 2026 whether "Decision 0003 gets two lines reworded in #310's pull request", with both wordings, and answered "Yes to all"; they are in that record. Its old revisit clause also named research issue #13, which decision 0006 has since answered while keeping the constraint.
- **The app keeps the earlier versions itself.** No feature of the database was found that does it, which the reference marks as unverified for SQLite, so the write path of decision 0006 does, and every migration carries the earlier versions forward (the domain model, section 8).
- **Backups copy the file while the server runs.** Pictures sit in that file (decision [0012](0012-pictures-in-the-database.md)), so one copy covers both.
- **Three SQLite behaviours are not researched yet.** Each gets a reference page before the feature that depends on it:
  - how SQLite enforces links between tables;
  - how strictly it types values;
  - text search that ignores case and accents.
- **Revisit** if the notebook needs more than one server process, the condition decision 0003 names, or if one of the three behaviours above turns out not to hold a rule the model asks storage to hold.
