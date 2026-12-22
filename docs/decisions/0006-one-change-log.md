# 0006. Every write is recorded once, in a history the live-update stream tails

- Status: Accepted
- Reworded: 20 December 2026, in the ontology's terms ([`ontology.md`](../design/ontology.md)), with the owner's approval of #319 on 20 December 2026 ("318 and 319 are worth doing now"). "Change log" became the history, "change set" a change, and "the session" in which the owner approved became the conversation; the history view keeps its name. The decision is unchanged
- Reworded: 20 December 2026, with the owner's approval while [#327](https://github.com/pvliesdonk/rpg-tracker/pull/327) was reviewed ("Yes, reword it"). A change is "one thing a user or the notebook itself did", where it was "one thing a user did": the notebook itself makes the one campaign, its lists and the roster ([flow page](../superpowers/specs/2026-12-20-capture-flow.md), section 8). The decision is unchanged
- Reworded: 22 December 2026, with the owner's approval in the conversation that orchestrated [#404](https://github.com/pvliesdonk/whatshisname/pull/404), answering Q28 ("Yes to the questions"). The consequence on restores names the generation of decision [0014](0014-backups-and-restores.md), where it said "Nothing is lost settles how". The decision is unchanged
- Date: 19 December 2026
- Decided by: the owner, on 19 December 2026, approving the verdict of research issue [#13](https://github.com/pvliesdonk/rpg-tracker/issues/13) and its pull request [#314](https://github.com/pvliesdonk/rpg-tracker/pull/314) in the conversation ("This sounds good", then "Already reviewed and approved. That likely means a decision record on top is a good idea"); recorded by the agent

## Context

The product spec (`docs/superpowers/specs/2026-12-12-party-notebook-design.md`, provisional) asks for two things that both follow every write:

- A change log, in the spec's words: "append-only. Who, when, object type and id, action (create, update, delete, restore), and the state before and after. This drives the history view and undo" (§5). Undo "reverts exactly that action" (§6).
- Live updates: all open devices see a change within a second or two, over server-sent events, and "after a reconnect, the device must end up consistent with the server" (§8).

Research issue #13 asked whether these are one mechanism or two. The roadmap held three milestones on the answer, because "the first of them to be built fixes how" every write is recorded. Decision [0003](0003-single-server-process.md) names #13 in its revisit clause.

The evidence is in three references, all read on 19 December 2026:

- [commit order and sequence numbers](../design/reference/database-commit-order.md);
- [resuming a server-sent event stream](../design/reference/server-sent-events-resume.md);
- [published patterns for history and live updates](../design/reference/change-history-and-live-update-patterns.md).

The working notes on #13 compare the options in full.

## Options considered

The summaries below are the record writer's.

- **An event log as source of truth (event sourcing).** Current state is derived from the event log. Fowler: "Event-sourcing introduces a lot of issues", among them events whose schema changes over time, and replay against outside systems. No requirement asks for the history to be the system of record.
- **The history as a record, and the stream as its tail.** The tables hold current state. Each write also records its change in the history, in the same database transaction. The history view reads the history, and the stream sends what comes after a device's position.
- **Two records.** A history table in the database, plus an in-memory broadcast sent after commit. After any gap, including every server restart, the device refetches what it shows. Rails's broadcasts work this way: "they'll not get the broadcast should they connect later".

## Decision

The history as a record, and the stream as its tail. In detail:

- **One transaction per write.** Every write is one database transaction that changes the tables and records one change (one thing a user or the notebook itself did, which may touch several things) in the history, which is only ever added to. Nothing writes domain data any other way.
- **The tables stay the system of record.** The history is a record of changes, not the source the tables are rebuilt from.
- **Numbered in commit order.** The database numbers each change in the order the writes commit, so a reader asking for everything after N never misses one. Neither an application-generated id nor a timestamp follows commit order, so neither may serve as the position.
- **The views read the history.** The history view, Recently deleted, undo and restore all read it, and each undo or restore is a new change.
- **The stream is the history's tail.** It sends changes after a device's position, using the number as the server-sent event id, so a reconnecting browser's `Last-Event-ID` names the position. A first load or a reload reads a snapshot that states the position it matches, and opens the stream from there.
- **The wake-up is a hint.** After a commit, an in-memory signal wakes the open streams, which then read from the history. The signal carries no data and may be lost; it is not a second record.

## Consequences

- **Capture at the table builds the write path.** Its first write records its change, though nothing reads it yet.
- **The database must number writes in commit order.** SQLite does this through its single writer. A plain PostgreSQL sequence does not, because `nextval` is never rolled back and concurrent writers can commit out of order. The domain model (#310) chooses the database and designs what a change holds.
- **History is kept indefinitely.** Restore needs it, so the history is never pruned, and the states it holds must stay readable after schema migrations.
- **A restore rewinds the numbering.** A restored backup carries the numbering as it stood, so the stream's position needs a part that changes on restore. That part is the generation of decision [0014](0014-backups-and-restores.md).
- **Refusing a position must not end the stream.** A non-200 answer ends an `EventSource` for good, so the server answers an unusable position with a stream whose first event says "start over".
- **Left to Live between devices:** whether an event carries the change or only a position, and when a long gap gets a snapshot instead of a replay.
- **Decision 0003 stands.** The record of every change is in the database, and only the wake-up is in memory. Its reason narrows, but nothing asks for a second process.
- **Revisit** if a requirement makes the history the system of record (for example offline sync, a non-goal of the spec), or if the chosen database cannot number writes in commit order.
