# 0016. A write carries what makes it safe to repeat and to meet another

- Status: Accepted
- Date: 23 December 2026
- Decided by: the owner, in the conversation that researched issue [#391](https://github.com/pvliesdonk/whatshisname/issues/391): answering Q6 on 22 December 2026 ("per field", [round 1](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7968419999)), agreeing to Q7 and Q17 on 23 December 2026 ("9 to 17 accepted an 7 as well", [round 2](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7982528238)) and to Q18 the same day ("18, 19 agreed", [round 3](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7984399114)); then approving the design on 23 December 2026, after [#437](https://github.com/pvliesdonk/whatshisname/pull/437) merged ("Yes", [comment](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7986497948)); recorded by the agent

## Context

The [flow page](../superpowers/specs/2026-12-20-capture-flow.md), sections 2, 3 and 5, asks three things of a save: a retry never doubles, a correction never overwrites silently, and two phones that start a session together get one. It left how to the design of the API.

The evidence is in two references, read on 22 December 2026: [recognising a repeated request](../design/reference/recognising-a-repeated-request.md), which observed Chromium sending a POST twice by itself, and [refusing a write when the resource has changed](../design/reference/http-conditional-requests.md). The [API design](../superpowers/specs/2026-12-23-api-design.md), section 4, holds the details.

## Options considered

The summaries below are the record writer's, from the design page, the round comments on #391 and the references.

- **Recognising a repeat** (Q7).
  - *An `Idempotency-Key` header on every write, with a table of keys.* The first proposal. The owner: "can this not be done simpler?"
  - *A value in the body of writes that add, stored on the change.* No table and no special header; other writes do not need it.
  - *Comparing contents.* Simplest, but it guesses: two people may mean to add the same words.
- **Refusing a correction** (Q6).
  - *Per entity*, with `ETag` and `If-Match`. Two people correcting a title and a summary would refuse each other.
  - *Per field*, against the version the user started from.

## Decision

- **A write that adds** carries `request_id`, a random value the client makes for the unsaved text. The server stores it on the change, with a fingerprint of the request. The same request again does nothing and is answered with what is there now; the same value with another request is refused.
- **A write that changes what exists** carries `based_on`, the position (decision [0018](0018-shape-of-a-change.md)) of the read it started from. It is refused when a field it would change was changed since, with the present value. A field that already has the value sent is no conflict, so a correction that arrives twice succeeds quietly.
- **A write that starts a session** carries `follows`, the session it follows.
- **A correction sends only the fields it changes. An action has an address of its own**, and what belongs together travels in one request and becomes one change.

## Consequences

The reasoning below is the record writer's.

- **The `change` table gains two columns**, `request_id` and `request_fingerprint` ([storage design](../superpowers/specs/2026-12-22-storage-design.md), section 2). They are a device of storage and do not appear in the history. Decision [0009](0009-current-and-versions-tables.md) stands.
- **The client keeps the whole request with the unsaved text**, and sends the same one on a retry.
- **A test fails when a write carries none of `request_id`, `based_on` and `follows`**, or adds something without a `request_id`.
- **A start by hand may be refused on a late retry** although it worked. It holds no text, so nothing is lost.
- **Revisit** if use at the table shows refusals people do not understand.
