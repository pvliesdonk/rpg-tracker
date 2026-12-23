# 0015. The API serves resources, addressed by identifier, and changes to it only add

- Status: Accepted
- Date: 23 December 2026
- Decided by: the owner, in the conversation that researched issue [#391](https://github.com/pvliesdonk/whatshisname/issues/391): answering Q1 (resources), Q2 (texts and mentions) and Q3 (addresses) on 22 December 2026 ("resources. We don't know what kind of screens we want to make in the future", "agreed", and "ideally we would have recognizable urls. I understand the difficulty though. So this, with maybe an alias later", [round 1](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7968419999)), and agreeing to Q9 (what comes whole), Q14 (domain rules in the server) and Q15 (only add) on 23 December 2026 ("9 to 17 accepted an 7 as well", [round 2](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7982528238)); then approving the design on 23 December 2026, after [#437](https://github.com/pvliesdonk/whatshisname/pull/437) merged ("Yes", [comment](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7986497948)); recorded by the agent

## Context

Storage and the API (the [roadmap](../design/roadmap.md)) asks for one design of the API on which every product milestone builds. The screens exist already, on sample data, with input shapes made for them. The owner expects other interfaces later, and [#278](https://github.com/pvliesdonk/whatshisname/issues/278) lets a program outside the browser use the API.

The evidence is in one reference, read on 22 December 2026: [what published API guidelines say](../design/reference/http-api-design-guides.md). The [API design](../superpowers/specs/2026-12-23-api-design.md), sections 1 to 3, 10 and 12, holds the details.

## Options considered

The summaries below are the record writer's, from the design page, the round comments on #391 and the references.

- **What the API serves** (Q1).
  - *Resources*: a campaign, an entity with its journal, a session. Any client can combine them, at the price of a few more requests.
  - *An answer for each screen*, as the screens' input shapes are now. One request fills a screen, but each new screen or interface needs a route of its own.
- **Addresses** (Q3).
  - *Identifiers.* They never change and are never handed out twice (decision [0010](0010-identifiers-and-moments.md)).
  - *Readable addresses.* Two entities may share a title, and a title changes, so such an address is not unique and does not last.
- **Changing the API later** (Q15).
  - *Only add.* Clients ignore what they do not know.
  - *A version in the address.* Two versions then have to be kept working at once.

## Decision

- **The API serves resources**, each carrying what is worked out about it, such as a session's number or the purse's totals. The rules of the domain live in the server, and a client works out none of them.
- **Everything in a campaign sits directly under it**: `/api/campaigns/{campaign_id}/entities/{entity_id}`. An identifier is a UUID as text that a client never interprets. Names are the ontology's words in `snake_case`.
- **A text is sent as it is stored**, with its mention tokens, and beside it a list of the entities it mentions with their present titles.
- **A campaign's lists, sessions and entities come whole.** The history and search results come in pages.
- **Changes to the API only add**, and there is no API version in the address. A request with an unknown field is refused.

## Consequences

The reasoning below is the record writer's.

- **Connecting the existing screens is rework**: their input shapes are not what the API serves (design page, section 10).
- **The purse's totals leave the client.**
- **A readable alias can be added later** without changing an address.
- **A removal or renaming breaks programs outside the browser**, so it needs a decision of its own.
- **Revisit** if a campaign grows so large that its entities no longer come whole in a usable time on a phone.
