# 0010. Identifiers are UUIDv7 in 16 bytes, and moments are UTC text from the server's clock

- Status: Accepted
- Date: 22 December 2026
- Decided by: the owner, in the conversation that researched issue [#390](https://github.com/pvliesdonk/whatshisname/issues/390): agreeing to Q2 on 21 December 2026 ("Q1-q7 agreed", [round 1](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7928847083)) and to Q11 and Q12 on 22 December 2026 ("Apart from q15 all agreed", [round 2](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7939589448)); then approving the verdict on 22 December 2026, after [#396](https://github.com/pvliesdonk/whatshisname/pull/396) merged ("Q27 was agreed. Lets do this", [comment](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7947328366)); recorded by the agent

## Context

Every thing the model records needs an identifier that stays its own, and every change records a moment (the [ontology](../design/ontology.md), Change). Decision [0006](0006-one-change-log.md) already rules that neither an identifier made by the app nor a timestamp follows commit order, so neither may serve as a position in the history; the change number does (decision [0009](0009-current-and-versions-tables.md)). What remained open was how identifiers, moments and a session's date are stored. How an identifier looks in the API is research issue [#391](https://github.com/pvliesdonk/whatshisname/issues/391)'s.

The evidence is in one reference, read on 21 and 22 December 2026: [how strictly SQLite types values, and how it stores identifiers and moments](../design/reference/sqlite-values.md). The [storage design](../superpowers/specs/2026-12-22-storage-design.md), section 4, holds the details.

## Options considered

The summaries below are the record writer's, from the design page, the round comments on #390 and the reference.

- **Identifiers** (Q11).
  - *A UUIDv7 as its 16 bytes, in a `BLOB`.* RFC 9562: UUIDs "SHOULD be stored within database applications as the underlying 128-bit binary value" where feasible. Python's `uuid.uuid7()` exists since Python 3.14. Its bytes sort in the order the values were made; 100,000 rows took about 5.3 MB with BLOB keys against 9.3 MB with text keys. Python's `sqlite3` cannot bind a `uuid.UUID`, so the app converts.
  - *The same UUIDv7 as its text.* It sorts the same and reads more easily, at nearly twice the space, and a text key was not found by the same value in upper case.
  - *SQLite's own integer row ids.* Without AUTOINCREMENT, deleting the largest row lets its number be handed out again, and a restore hands out again every number given after the backup was taken. The change number keeps this form because its order is the point, and changes are never deleted.
- **Moments** (Q2, Q12). SQLite stores a moment as ISO-8601 text, as a Julian day number or as Unix time, and its functions accept an impossible date such as `'2026-02-30'`, which became 2 March. Text sorts correctly only when every moment has one form. A moment could come from the phone or from the server.

## Decision

- **Identifiers.** Every thing's identifier is a UUIDv7, made by the server, stored as its 16 bytes in a `BLOB` column that a `CHECK` holds to 16 bytes. The change number stays an integer in commit order.
- **Moments.** A change's moment is the server's clock, in UTC, stored as text in the one form `YYYY-MM-DDTHH:MM:SS.sssZ`, with a named `CHECK` that refuses any other form. A moment never orders anything; the change number does.
- **Dates.** A session's date is stored as `YYYY-MM-DD`, held the same way. It stays the date on the phone that started the session ([flow page](../superpowers/specs/2026-12-20-capture-flow.md), section 3).
- **No default adapters.** Python's default datetime adapters for `sqlite3`, deprecated since Python 3.12, are not used; the access layer writes these text forms itself.

## Consequences

The reasoning below is the record writer's.

- **An identifier is never handed out twice**, not after a restore and not after a table rebuild, and it can be made before the write that stores it.
- **The access layer converts at the edge**: identifiers to and from bytes, moments to and from their one text form. The `CHECK`s refuse a value that skipped it.
- **A user's clock does not order or date a change.** A session's date stays the phone's, as the flow page has it, and the session a change belongs to is worked out from the moment.
- **The mention token is not part of this decision.** The design page spells it with the entity's identifier in its canonical text form; that spelling is the agent's, which the owner left to the design page (section 4, Q24).
- **Revisit** if a client has to make identifiers itself, or if a moment needs to be finer than a millisecond.
