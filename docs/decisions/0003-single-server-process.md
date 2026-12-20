# 0003. The notebook runs as one server process

- Status: Accepted
- Reworded: 20 December 2026. The consequence on one group and the revisit clause, in the wording the owner approved on 19 December 2026 in the conversation that researched [#310](https://github.com/pvliesdonk/rpg-tracker/issues/310) ("Decision 0003 gets two lines reworded in #310's pull request", answered "Yes to all"). Before, they read "The notebook serves one group; a second group runs its own" and "Revisit if the notebook is offered to more than one group per install, or if #13's answer puts live updates in the database, which would remove the reason for this constraint"
- Date: 13 December 2026
- Decided by: the owner, in approving the foundation design (`docs/superpowers/specs/2026-12-13-repo-foundation-design.md`), whose section 13 asks for this constraint "to be recorded as a decision rather than left as an accident"

## Context

The product spec (`docs/superpowers/specs/2026-12-12-party-notebook-design.md`, provisional) sends live updates to every open device over Server-Sent Events, and keeps the data in SQLite on one data volume (sections 8 and 12). Its users, in section 2: "About six people: five players and the DM."

The foundation design's section 13 states the constraint that follows: "Live updates held in the server's memory mean one server process. Fine for six people; to be recorded as a decision rather than left as an accident."

The roadmap records it the same way, under Live between devices: "Live updates held in the server's memory mean one server process. Recorded as a decision in the foundation […]; not knowing more changes nothing now."

## Options considered

The reasoning below is the record writer's, not the owner's.

- **One process.** Live updates pass between requests in memory; SQLite is written by one process. Nothing else runs beside the server.
- **Several processes or machines.** Live updates would need a channel between processes (a message broker, or the database itself as one), and SQLite shared between writers, or a database server instead. That is more to run and to back up, for a load that six people do not produce.

## Decision

The notebook runs as one server process, in one container. State that must reach every device (who is connected, which events to send) may be held in that process's memory.

## Consequences

- No horizontal scaling. One notebook serves one operator's campaigns: one group, or a few, such as a club's. An operator who needs more than one process can serve runs a second notebook.
- A restart drops every live connection and whatever was held in memory. Clients reconnect and catch up; how they catch up is open, and research issue #13 asks whether change history and the live-update stream are one mechanism or two.
- One process is one point of failure (threat model, T5). For this group that is accepted; the operator restarts it.
- The server must not be started with several workers (`uvicorn --workers N`, or several replicas in compose). The image and its compose example must start exactly one (noted on #20).
- Revisit if the load outgrows one process.
