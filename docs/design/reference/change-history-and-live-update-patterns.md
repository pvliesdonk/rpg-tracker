---
type: Reference
title: Recording changes and sending them live, in published patterns and sync engines
description: What event sourcing, the transactional outbox, audit logging, Replicache's poke and pull, Rails broadcasts, Electric's offsets and django-simple-history each say about keeping a history of changes and telling other clients about them, including how a client catches up after a gap.
subject_version: "Pages as published on 19 December 2026 (Fowler 2005 and 2017; microservices.io; Replicache docs; Rails 8 guides; Turbo handbook; Electric docs; django-simple-history latest)"
valid_for: "Pages as of December 2026 (re-read on review)"
generated:
  by: process:researching-references
  at: 2026-12-19T14:00:00+01:00
stale_after: 2027-06-19T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-19T14:30:00+01:00
status: stable
sources:
  - id: fowler-es
    title: Martin Fowler, "Event Sourcing" (2005)
    resource: https://martinfowler.com/eaaDev/EventSourcing.html
    accessed: 2026-12-19
  - id: fowler-ed
    title: Martin Fowler, "What do you mean by 'Event-Driven'?" (2017)
    resource: https://martinfowler.com/articles/201701-event-driven.html
    accessed: 2026-12-19
  - id: ms-outbox
    title: "Chris Richardson, microservices.io, Pattern: Transactional outbox"
    resource: https://microservices.io/patterns/data/transactional-outbox.html
    accessed: 2026-12-19
  - id: ms-audit
    title: "Chris Richardson, microservices.io, Pattern: Audit logging"
    resource: https://microservices.io/patterns/observability/audit-logging.html
    accessed: 2026-12-19
  - id: rep-how
    title: Replicache docs, "How Replicache Works"
    resource: https://doc.replicache.dev/concepts/how-it-works
    accessed: 2026-12-19
  - id: rep-pull
    title: Replicache docs, "Pull Endpoint"
    resource: https://doc.replicache.dev/reference/server-pull
    accessed: 2026-12-19
  - id: rep-gv
    title: Replicache docs, "The Global Version Strategy"
    resource: https://doc.replicache.dev/strategies/global-version
    accessed: 2026-12-19
  - id: rails-cable
    title: Rails Guides, "Action Cable Overview" (§5.2 Broadcastings)
    resource: https://guides.rubyonrails.org/action_cable_overview.html
    accessed: 2026-12-19
  - id: turbo-streams
    title: Turbo Handbook, "Come Alive with Turbo Streams"
    resource: https://turbo.hotwired.dev/handbook/streams
    accessed: 2026-12-19
  - id: electric-http
    title: Electric docs, "HTTP API" (electric-sql.com now redirects to electric.ax)
    resource: https://electric.ax/docs/api/http
    accessed: 2026-12-19
  - id: dsh-issues
    title: django-simple-history docs, "Common Issues"
    resource: https://django-simple-history.readthedocs.io/en/latest/common_issues.html
    accessed: 2026-12-19
---

# Recording changes and sending them live, in published patterns and sync engines

How others keep a history of changes and tell other clients about them: as
one record, as two, or with the history as the system of record. Read it
before designing how a write is recorded or how a device catches up after a
gap. Quotes are from the authors' own pages; what each means for this
notebook is in research issue #13, not here.

## Scope

- Covers: event sourcing and its stated costs; the transactional outbox;
  audit logging; Replicache's poke, pull and cookie; Rails Action Cable and
  Turbo broadcasts; Electric's offsets and `must-refetch`; history written
  from ORM signals.
- Does not cover: CRDTs and offline sync (offline use is a non-goal of the
  product spec), message brokers.
- Depended on by: no code yet.

## Claims

### Event sourcing

- "The official system of record can either be the event logs or the current
  application state." [source: fowler-es]
- "Event-sourcing introduces a lot of issues"; replay "becomes problematic
  when results depend on interactions with outside systems"; "we have to
  figure out how to deal with changes in the schema of events over time";
  and "many people find the event processing adds a lot of complexity to an
  application". [source: fowler-ed] (Event Sourcing)
- Fowler separates event notification, event-carried state transfer and
  event sourcing, in which "the event store becomes the principal source of
  truth". [source: fowler-ed]

### The transactional outbox and audit logging

- Sending a message inside the transaction is unreliable because the
  transaction may not commit; sending after commit is unreliable because
  "there's no guarantee that it won't crash before sending the message".
  The outbox stores the message in the same transaction as the change, and a
  relay sends it. [source: ms-outbox] (Problem, Solution)
- Its stated drawback is that it is "potentially error prone since the
  developer might forget to publish the message/event after updating the
  database". [source: ms-outbox] (Resulting context)
- Audit logging records user activity in a database; "the auditing code is
  intertwined with the business logic", and event sourcing is named as "a
  reliable way to implement auditing". [source: ms-audit]

### Replicache: a poke, then a pull from a cookie

- A poke "doesn't contain any actual data. All the poke does is tell the
  client that it should pull again soon." [source: rep-how]
- A pull returns the difference between the state named by the client's
  cookie and now; when the cookie "is invalid or not known to the server",
  the server answers `clear` followed by the whole state. [source: rep-pull]
- The Global Version strategy keeps one version in the database, increments
  it on each push and stamps each row with it, and soft-deletes rows; "all
  pushes server-wide are serialized". [source: rep-gv]
- Its catch-up compares row versions; it does not replay a log of changes.
  [source: rep-gv]

### Rails: broadcasts without replay

- "Broadcastings are purely an online queue and time-dependent. If a
  consumer is not streaming (subscribed to a given channel), they'll not get
  the broadcast should they connect later." [source: rails-cable] (§5.2)
- Turbo's handbook advises making "the entire application work as it would
  if Turbo Streams were not available, then layer them on". [source:
  turbo-streams]

### Electric: one log, read from an offset

- A client asks for a shape's log from `offset=-1` (the start), then from the
  offset each response gives it, in live mode by long-polling or server-sent
  events. [source: electric-http]
- The control message `must-refetch` tells the client to "throw away their
  local shape data and re-sync from scratch". [source: electric-http]
- Its OpenAPI description answers a vanished offset with 409 and a
  `must-refetch` body. [unverified] Read once in the project's
  `website/electric-api.yaml` by a research agent; not re-found in the prose
  documentation.

### History written from ORM signals

- django-simple-history writes history from `post_save`, so "queryset
  updates will not save history (since no `post_save` signal is sent)"; bulk
  operations need its own helpers. [source: dsh-issues]

## Where this project departs from the subject

Nothing is built yet.

## Not covered

- PaperTrail and other history libraries: one example of the signal-based
  kind was enough.
- Linear's and Figma's sync engines: no first-party description was read.
