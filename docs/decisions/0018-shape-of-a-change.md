# 0018. A change has one shape everywhere, and every read names its position in the history

- Status: Accepted
- Date: 23 December 2026
- Decided by: the owner, in the conversation that researched issue [#391](https://github.com/pvliesdonk/whatshisname/issues/391): agreeing to Q10 ("9 to 17 accepted an 7 as well", [round 2](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7982528238)) and to Q19 ("18, 19 agreed", [round 3](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7984399114)) on 23 December 2026; then approving the design on 23 December 2026, after [#437](https://github.com/pvliesdonk/whatshisname/pull/437) merged ("Yes", [comment](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7986497948)); recorded by the agent

## Context

Decision [0006](0006-one-change-log.md) made the history and the live updates one mechanism, and left open whether an event carries the change or only a position. Decision [0014](0014-backups-and-restores.md) gave a position a part that changes on restore, the generation. How either looks to a client was left to #391.

The evidence is in two references: [published change feeds](../design/reference/published-change-feeds.md), read on 22 December 2026, and [resuming a stream](../design/reference/server-sent-events-resume.md), read on 19 December 2026. The [API design](../superpowers/specs/2026-12-23-api-design.md), sections 3, 6 and 7, holds the details.

## Options considered

The summaries below are the record writer's, from the design page, the round comments on #391 and the references.

- **What a change carries** (Q10).
  - *Each thing it touched, whole, as it was afterwards.* That is what a version is, and what Google Calendar and Kubernetes send.
  - *The state before as well.* None of the five published feeds read does so, and the previous version already gives it.
  - *Only a position.* Every reader then has to ask what happened.
- **What an open screen does with a change** (Q19).
  - *Read again what it shows.* One or two small requests for each change.
  - *Patch its own copy.* Renaming an entity also changes every entry that mentions it, so the client would need the server's rules.

## Decision

- **A change says** its position, its moment, who made it, and each thing it touched as it was afterwards, with the names of the fields that differ from before. It holds recorded facts and no worked-out ones, except the present name of who made it.
- **The history, the live updates, undo and an export use this one shape.** It is plain JSON in the ontology's words, readable outside the app.
- **Every read names its `position`**, read in the same database transaction as the data. It holds the generation and the change number as one text that a client only hands back.
- **An open screen reads again what it shows** when a change arrives.
- **An unknown position** gets 410 on a read, and on the stream a first event that says to start over.

## Consequences

The reasoning below is the record writer's.

- **Decision 0006 stands, refined**: an event carries the change. When a long gap gets a fresh read instead of a replay stays with Live between devices.
- **A position is also what a correction is based on** (decision [0016](0016-writes-that-meet-and-repeat.md)), so no resource needs a version of its own.
- **After a restore every client reads afresh.**
- **Whether the export carries the history** stays with Taking it with you.
- **The notebook's own history has no address**, because it would show every user's login identity.
- **Revisit** if reading again after each change becomes slow on a phone.
