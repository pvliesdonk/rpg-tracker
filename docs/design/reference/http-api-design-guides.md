---
type: Reference
title: What published HTTP API guidelines say about resources, views, collections, changes and actions
description: What Google's AIPs, Zalando's and Microsoft's guidelines, the RFCs, GitHub and Stripe say about resources, views, worked-out fields, ids, names, paging, partial change, actions, atomic creation and compatibility, and how FastAPI and Pydantic tell absent from null.
subject_version: "Guidelines as published on 22 December 2026 (commits in the sources); FastAPI 0.168.3, Pydantic 2.14.4, Starlette 1.11.2"
valid_for: "Guidelines as of December 2026 (re-read on review); FastAPI 0.x, Pydantic 2.x"
generated:
  by: process:researching-references
  at: 2026-12-22T21:16:04+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T21:40:00+01:00
status: stable
sources:
  - id: google-aip
    title: "Google API Improvement Proposals, general AIPs at commit b78e92a (approved unless marked draft)"
    resource: https://github.com/aip-dev/google.aip.dev/tree/b78e92a9bfdaa03013e32325ba84068ebc570cd8/aip/general
    accessed: 2026-12-22
  - id: zalando
    title: "Zalando RESTful API and Event Guidelines, at commit 53e2970 (9 December 2026); rules cited by number"
    resource: https://github.com/zalando/restful-api-guidelines/tree/53e2970008ca2a59321daa507030774cbcf37662/chapters
    accessed: 2026-12-22
  - id: azure
    title: "Microsoft Azure REST API Guidelines, vNext at commit 1c58ca7 (last history entry 22 October 2026)"
    resource: https://github.com/microsoft/api-guidelines/blob/1c58ca7f1eb51768cb4e21facd6ce0154ee4db64/azure/Guidelines.md
    accessed: 2026-12-22
  - id: msgraph
    title: "Microsoft Graph REST API Guidelines, vNext at commit 1c58ca7"
    resource: https://github.com/microsoft/api-guidelines/blob/1c58ca7f1eb51768cb4e21facd6ce0154ee4db64/graph/GuidelinesGraph.md
    accessed: 2026-12-22
  - id: msgraph-coll
    title: "Microsoft Graph guidelines, article Collections, at commit 1c58ca7"
    resource: https://github.com/microsoft/api-guidelines/blob/1c58ca7f1eb51768cb4e21facd6ce0154ee4db64/graph/articles/collections.md
    accessed: 2026-12-22
  - id: newman-bff
    title: "Sam Newman, Pattern: Backends For Frontends (18 November 2015)"
    resource: https://samnewman.io/patterns/architectural/bff/
    accessed: 2026-12-22
  - id: ms-bff
    title: "Azure Architecture Center, Backends for Frontends pattern"
    resource: https://learn.microsoft.com/en-us/azure/architecture/patterns/backends-for-frontends
    accessed: 2026-12-22
  - id: fowler-tolerant
    title: "Martin Fowler, Tolerant Reader"
    resource: https://martinfowler.com/bliki/TolerantReader.html
    accessed: 2026-12-22
  - id: oas
    title: "OpenAPI Specification 3.2.1 (3.1.2 has the same readOnly text)"
    resource: https://github.com/OAI/OpenAPI-Specification/blob/main/versions/3.2.1.md
    accessed: 2026-12-22
  - id: rfc9557
    title: "RFC 9557, Timestamps with Additional Information (April 2024)"
    resource: https://www.rfc-editor.org/rfc/rfc9557
    accessed: 2026-12-22
  - id: rfc9562
    title: "RFC 9562, Universally Unique IDentifiers (May 2024, obsoletes RFC 4122)"
    resource: https://www.rfc-editor.org/rfc/rfc9562
    accessed: 2026-12-22
  - id: rfc8288
    title: "RFC 8288, Web Linking"
    resource: https://www.rfc-editor.org/rfc/rfc8288
    accessed: 2026-12-22
  - id: rfc5789
    title: "RFC 5789, PATCH Method for HTTP"
    resource: https://www.rfc-editor.org/rfc/rfc5789
    accessed: 2026-12-22
  - id: rfc6902
    title: "RFC 6902, JSON Patch"
    resource: https://www.rfc-editor.org/rfc/rfc6902
    accessed: 2026-12-22
  - id: rfc7396
    title: "RFC 7396, JSON Merge Patch (obsoletes RFC 7386)"
    resource: https://www.rfc-editor.org/rfc/rfc7396
    accessed: 2026-12-22
  - id: rfc9110
    title: "RFC 9110, HTTP Semantics (STD 97)"
    resource: https://www.rfc-editor.org/rfc/rfc9110
    accessed: 2026-12-22
  - id: rfc9205
    title: "RFC 9205, Building Protocols with HTTP (BCP 56)"
    resource: https://www.rfc-editor.org/rfc/rfc9205
    accessed: 2026-12-22
  - id: github-versions
    title: "GitHub REST API docs, API Versions"
    resource: https://docs.github.com/en/rest/about-the-rest-api/api-versions
    accessed: 2026-12-22
  - id: github-paging
    title: "GitHub REST API docs, Using pagination in the REST API"
    resource: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api
    accessed: 2026-12-22
  - id: github-issues
    title: "GitHub REST API docs, REST API endpoints for issues"
    resource: https://docs.github.com/en/rest/issues/issues
    accessed: 2026-12-22
  - id: stripe-paging
    title: "Stripe API reference, Pagination"
    resource: https://docs.stripe.com/api/pagination
    accessed: 2026-12-22
  - id: stripe-expand
    title: "Stripe API reference, Expanding Responses"
    resource: https://docs.stripe.com/api/expanding_objects
    accessed: 2026-12-22
  - id: stripe-v2
    title: "Stripe docs, API v2 overview"
    resource: https://docs.stripe.com/api-v2-overview
    accessed: 2026-12-22
  - id: stripe-blog
    title: "Stripe engineering blog, APIs as infrastructure: future-proofing Stripe with versioning (5 August 2017)"
    resource: https://stripe.com/blog/api-versioning
    accessed: 2026-12-22
  - id: fastapi-updates
    title: "FastAPI 0.168.3 docs, Body - Updates"
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/tutorial/body-updates.md
    accessed: 2026-12-22
  - id: fastapi-notes
    title: "FastAPI release notes (0.132.0)"
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/release-notes.md
    accessed: 2026-12-22
  - id: stripe-versions
    title: "Stripe docs, API versioning"
    resource: https://docs.stripe.com/api/versioning
    accessed: 2026-12-22
---

# What published HTTP API guidelines say about resources, views, collections, changes and actions

What the large published guidelines, the RFCs and two well-known public APIs say about shaping an HTTP API. It recommends nothing. Lists of changes with a resume token are in [published change feeds](published-change-feeds.md).

## Scope

- Covers: Google's AIPs, Zalando's and Microsoft's guidelines, the RFCs they rest on, GitHub's and Stripe's documented choices, and what FastAPI and Pydantic do with absent and null fields, custom verbs, UUIDs and moments.
- Does not cover: [conditional requests](http-conditional-requests.md), [repeated requests](recognising-a-repeated-request.md), [error bodies](http-api-errors.md), authentication.
- Depended on by: the API design of research issue #391, of which reading is built ([API](../api.md)).
- Observations ran on FastAPI 0.168.3, Pydantic 2.14.4, Starlette 1.11.2 and Python 3.15.2 (`uv.lock`), through Starlette's `TestClient`; each marker gives the declaration and the request.
- "Resource" and "collection" are the sources' words, not terms of the [ontology](../ontology.md).

## Claims

### Resources, and views made for one screen

- Google models an API as named resources (nouns) with a few standard methods: Get, List, Create, Update and Delete. A resource's schema must be the same in every method that takes or returns it. [source: google-aip] (AIP-121)
- An API "identical to the underlying database schema is actually an anti-pattern". [source: google-aip] (AIP-121) Zalando: "thin wrappers around databases" tend "to shift business logic to the clients". [source: zalando] (#139)
- Zalando sizes a resource for "90% of all its client's use cases"; filtering and embedding serve the rest. [source: zalando] (#140)
- Newman's backend for frontend (BFF) is one server component per user experience, "tightly coupled to a specific user experience", usually kept by the team that owns the interface. A general-purpose API can be successful if the interfaces "want to make the same or very similar sorts of calls". [source: newman-bff]
- For an application with only a web interface, Newman suspects a BFF makes sense only with "a significant amount of aggregation required on the server-side"; for a mobile interface or a third party with its own needs he would "strongly consider" one each from the outset. [source: newman-bff] (When To Use)
- Microsoft says the pattern might not suit when "Interfaces make the same or similar requests to the backend" or "Only one interface interacts with the backend". [source: ms-bff]
- Newman reports that without BFFs common logic often ends up "baked into the different clients themselves", where duplication is hard to see. [source: newman-bff] (And Reuse)

### Asking for less or more of a resource

- Google's primary pattern is a `view` enumeration with at least `BASIC` and `FULL`; List should default to `BASIC`. Fields may be added to a view, never removed. A field mask is the alternative, as a query parameter or header. [source: google-aip] (AIP-157)
- Zalando has `fields` to filter and `embed` to include sub-resources, and notes that OpenAPI "doesn't support you in formally specifying different return object schemes depending on a parameter". [source: zalando] (#157, #158) A type generated from OpenAPI then cannot follow the parameter (an inference).
- Google forbids a repeated field from holding another resource's body inline (AIP-144), and advises against embedding a resource in another: it complicates deletion, bypasses permissions and couples the two. Internal-only APIs with tightly related lifecycles are excepted (AIP-122). [source: google-aip]
- Stripe's v1 `expand` replaces an id with the object, up to four levels deep, and warns that deep expansion of lists may be slow. [source: stripe-expand] In v2 "The `expand` parameter isn't supported"; some endpoints have `include` for extra fields. [source: stripe-v2]

### Worked-out fields

- An `OUTPUT_ONLY` field is given in responses; a value sent in a request must be ignored and must not raise an error. One listed use: "Derived or structured information based on original user input". [source: google-aip] (AIP-203)
- Zalando wants one schema for reading and writing, with `readOnly` and `writeOnly` marking the differences; the server may ignore or reject a `readOnly` value, and should document rejection. [source: zalando] (#252)
- OpenAPI says the same: a server "MAY either ignore a `readOnly` field or treat it as an error", and stripping such fields before sending a resource back "is burdensome for clients". [source: oas] (Validating readOnly and writeOnly)
- Azure differs twice. A read-only value that is sent must fail the request, "unless the passed-in value matches the resource's current value" in one table and always with a 400 in the next. And: do not add fields "if the value is easily computable from other fields". [source: azure] (Resource Schema & Field Mutability; Processing Rules)
- A Pydantic `computed_field` appears in the output schema as `readOnly: true` and required, and is absent from the input schema; a value sent for it is ignored, as any unknown field is by default. [observed: a model with computed_field length, used as body and return type of one route; POST with length 99 answered 200 with length 3] When the two schemas split: [fastapi-openapi.md](fastapi-openapi.md).

### Identifiers

- UUIDs should be treated "as opaquely as possible". [source: rfc9562] (§6.12) More on UUIDv7 as a key: [sqlite-values.md](sqlite-values.md).
- As text a UUID should be in "hex-and-dash" form; the letters "may be all uppercase, all lowercase, or mixed case". The RFC names no preferred case. [source: rfc9562] (§4)
- Azure compares ids case-sensitively (JSON), yet treats a UUID in a path the same in either case (URLs). [source: azure]
- Pydantic accepts a UUID in upper case, without hyphens, in braces or as a `urn:uuid:`, and always writes lower-case hex-and-dash. [observed: field id of type uuid.UUID; the four forms posted, each echoed as f81d4fae-7dec-11d0-a765-00a0c91e6bf6]
- Ids are strings, not numbers. [source: google-aip] (AIP-122) [source: zalando] (#144, #174) Zalando avoids UUIDs where large-scale id generation is not needed, and says one used as an id should carry no `format` in the schema. [source: zalando] (#144)
- Stripe's ids carry a type prefix (`cus_`, `ch_`, `pi_`) in its examples. [source: stripe-expand] Why it does so: [unverified] no first-party page giving the reason was found; one would settle it.
- Google lets the client choose the id on creation (a must for APIs that manage resources, a should for those that carry data); the client can then "precalculate the resource name and use it in references from other resources". [source: google-aip] (AIP-133) Zalando says the id must not be passed in a POST body; when the client controls the id and all attributes, it uses PUT to the item's own path. [source: zalando] (POST, PUT)

### Nested or flat paths

- Google's resource name alternates collection and id (`publishers/123/books/les-miserables`), and a resource has at most one canonical parent. Where a child id is unique across parents, a Get may take `-` for the parent. [source: google-aip] (AIP-122, AIP-124, AIP-159)
- Zalando may nest a sub-resource that cannot exist without its parent; one that can be "accessed directly via its unique id" should be top-level. It should have at most three levels. [source: zalando] (#145, #147)
- Google names `Move` and `Rename` as rarely used, imperative operations for which a custom method is acceptable. [source: google-aip] (AIP-136) A resource must not change its name. [source: google-aip] (AIP-180) With the parent in the path, a move changes the address (an inference).

### Names, moments, enumerations, null

- JSON names: Azure requires camelCase. [source: azure] (JSON) Zalando requires snake_case "and never camelCase", while saying "No established industry standard exists". [source: zalando] (#118) Google defines fields in snake_case, mapped to "an appropriate naming convention in JSON"; query parameters are camelCase. [source: google-aip] (AIP-140, AIP-127) GitHub and Stripe use snake_case in the examples read. [source: github-paging] [source: stripe-paging]
- Collection names are plural in all three guidelines. [source: google-aip] (AIP-122) [source: zalando] (#134) [source: azure] (URLs) Path words are kebab-case for Zalando (#129) and preferably for Azure, camelCase for Google.
- Moments are RFC 3339 text. [source: azure] (JSON) [source: zalando] (#169) Zalando also requires upper-case `T` and `Z`, and recommends UTC without an offset. Names end in `_at` or say date or time (Zalando #235), or end in `_time` (AIP-142). [source: zalando] [source: google-aip]
- RFC 9557 (April 2024) updates RFC 3339: `Z` now means that UTC is known and the local offset is not; `+00:00` still implies UTC is the preferred reference. It also adds an optional suffix such as `[Europe/Paris]`. [source: rfc9557] (§1.2, §2.2, §4.1)
- Pydantic writes UTC as `Z`, keeps another offset as sent, cuts fractions to microseconds, and refuses an RFC 9557 suffix with 422. It accepts and returns a moment with no offset, though the schema says `date-time`. [observed: field at of type datetime; Z, +00:00 and -00:00 came back as Z, +02:00 unchanged, .123456789Z as .123456Z, no offset unchanged] `AwareDatetime` refuses a moment without an offset; the schema is the same. [observed: field at of type AwareDatetime; 2026-01-01T12:00:00 answered 422 timezone_aware]
- Enumeration values are `UPPER_SNAKE_CASE` for Google (AIP-126) and Zalando (#240). [source: google-aip] [source: zalando]
- Null and absent mean the same in Azure and Zalando, except in a merge patch. [source: azure] (JSON) [source: zalando] (#123) Azure's services must not send null at all; Zalando rejects it for booleans (#122). Stripe's example is full of nulls. [source: stripe-paging]

### Collections

- Google: pagination must be there "at the outset", since adding it later is backwards-incompatible: an old client silently gets only the first page. Declaring the fields is not enough: the default page size must be finite, though fetching all and paging in memory is "reasonable for initially-small collections". [source: google-aip] (AIP-158)
- Azure: a service should support paging "if there is ever a chance in the future that the number of items can grow to be very large"; adding it is a breaking change. [source: azure] (Collections) Graph: it should be there "from day one even for all collections", for the same reason. [source: msgraph-coll] (§4)
- Zalando requires paging only for lists "larger than just a few hundred entries" (#159), and says an object at the top level lets you "add pagination later, without breaking backwards compatibility" (#110). [source: zalando] The shape survives; a client that reads one page still misses items.
- The response is an object holding an array, never a bare array: Azure (`value` and `nextLink`), Zalando (`items`), Google (a repeated field and `next_page_token`). [source: azure] [source: zalando] (#110, #248) [source: google-aip] (AIP-158) GitHub returns either, by endpoint. [source: github-paging]
- Page tokens must be opaque; base-64 of a readable token "is **not** a sufficient obfuscation". [source: google-aip] (AIP-158) Stripe v1's cursor is an item's own id; v2 gives `next_page_url`. [source: stripe-paging] [source: stripe-v2]
- Cursor or offset: Zalando says to prefer cursors, since offsets duplicate or skip items when rows change between requests. Against that, offsets are more widely known and can jump to a page, and a wrongly built cursor can fail when its item was deleted. [source: zalando] (#160)
- Several offer both: Google allows an optional `skip` beside the token (AIP-158), Azure `skip` and `top` beside `nextLink`, and GitHub's endpoints use `page`, `before`/`after` or `since`. [source: google-aip] [source: azure] [source: github-paging] Azure requires documenting that items may be skipped or repeated. [source: azure]
- RFC 8288 defines the `Link` header; `rel="next"` appears in its examples. [source: rfc8288] (§3) GitHub pages with it. [source: github-paging] Zalando forbids it with JSON and puts links in the body. [source: zalando] (#166)
- Total counts: Zalando and Azure say to avoid them as costly; Google allows one, possibly an estimate. [source: zalando] (#254) [source: azure] [source: google-aip] (AIP-158)
- Google: add ordering or filtering only for an established need, because adding it later is easy and "removing it is a breaking change". [source: google-aip] (AIP-132)

### Changing part of a resource

- PUT replaces the state with the one enclosed. [source: rfc9110] (§9.3.4) Google discourages it: once a field is added, an old client's PUT wipes it. [source: google-aip] (AIP-134) Azure accepts that effect as the rule for its PUT. [source: azure] Graph says PUT should not be used for updates. [source: msgraph] (Behavior modeling)
- A PATCH must be applied entirely or not at all. It may also have side effects on other resources: "new resources may be created, or existing ones modified". [source: rfc5789] (§2)
- Merge patch (`application/merge-patch+json`): a member sent replaces, null removes, absent leaves alone. It cannot change part of an array, and does not suit data that uses explicit nulls. [source: rfc7396] (§1, §2)
- JSON Patch (`application/json-patch+json`) is a sequence of `add`, `remove`, `replace`, `move`, `copy` and `test`; it can append to an array but has no operation inside a text value. [source: rfc6902] (§4)
- Azure requires merge patch; Zalando prefers it, then JSON Patch, then POST; Google uses a field mask beside the body. [source: azure] [source: zalando] (PATCH) [source: google-aip] (AIP-134)
- FastAPI's docs use `model_dump(exclude_unset=True)` for a partial update. [source: fastapi-updates] An absent field is in neither that dump nor `model_fields_set`; an explicit null is in both. [observed: P with title and note as str or None, default None; the empty object gave an empty dump, note null gave note null]
- OpenAPI does not show that difference: such a field is `anyOf` string or null, not required, with no default. [observed: schema P]
- `title: str = "unset"` refuses null, but publishes the placeholder as the schema's default. [observed: null answered 422; the schema had default unset] Pydantic 2.14's `MISSING`, which its deprecation warning calls "no longer experimental", avoids that: `str | MISSING = MISSING` refuses null and has type string, not required, no default, and `model_dump()` leaves it out. [observed: absent, null and text values sent to a model typed that way; importing it from pydantic.experimental gave the warning]
- FastAPI parses a body sent as `application/merge-patch+json` or `application/json` alike, whichever is declared. `Body(media_type=...)` changes only the document. [observed: PATCH with both types to a route with and without that declaration, all 200] Without a JSON content type it answers 422. [observed: text/plain and no content type] The check dates from 0.132.0. [source: fastapi-notes]

### Actions

- Google: a custom method is `POST` to `/{resource}:verb` (GET if it only reads), used only where standard methods do not fit. State fields must not be writable by Update; a custom method changes them. [source: google-aip] (AIP-136, AIP-134) Azure uses the same form, always with POST. [source: azure] (Performing an Action)
- Zalando: "keep URLs verb-free"; a cancellation is posted to a `cancellations` resource, a lock is a PUT of `/article-locks/{id}`. [source: zalando] (#141, #138)
- GitHub locks an issue with PUT and unlocks it with DELETE on `/issues/{n}/lock`. [source: github-issues]
- Append: "Appending data to a resource's existing representation(s)" is a listed use of POST. [source: rfc9110] (§9.3.3) A patch that only appends lines needs no known starting point. [source: rfc5789] (§2)
- Restore: `Undelete` is a POST custom method on a soft-deleted resource, which Get still returns and List hides (AIP-164). `Rollback` to an earlier revision is one too (AIP-162, a draft). [source: google-aip]
- In FastAPI `/e/{id}:restore` works, but order matters: a plain `{id}` also matches `abc:restore`, so a POST on `/e/{id}` declared first takes the request. With `id: uuid.UUID` that is a 422; with `str` it runs the wrong route. Declaring the verb first, or using `{id:uuid}` in both paths, avoids it. [observed: POST routes in both orders, with str, uuid.UUID and the uuid path convertor]

### One write that creates several things

- When a POST creates one or more resources, the answer should be 201 with `Location` naming "the primary resource created" and a body "referring to the new resource(s)". [source: rfc9110] (§9.3.3)
- Google's `:batchCreate` makes several of one type "in a single transaction"; a synchronous one must be atomic, since a plain OK cannot say that part failed. [source: google-aip] (AIP-233) A custom method may stand for "database transactions". [source: google-aip] (AIP-121)
- Zalando answers any batch with 207 and a status per item, even when all succeed (#152); but several resources created atomically by one POST get 201. [source: zalando] (#152, POST)
- No guideline read describes a create whose text implies further resources of another type.

### Compatibility and versions

- Each of these is called breaking by at least one of Google, GitHub, Azure and Graph: removing or renaming anything, changing a type, a new required input, stricter validation. Google adds changed defaults and value formats, and whether a default is written out. [source: google-aip] (AIP-180, AIP-203) [source: github-versions] [source: azure] [source: msgraph]
- Not breaking: a new operation, optional input or response field. [source: github-versions] [source: google-aip] (AIP-180)
- A new enumeration value in a response: GitHub calls it additive. [source: github-versions] Google allows it with caution (AIP-180). [source: google-aip] Zalando and Graph call it breaking unless the enumeration was declared open. [source: zalando] (#107, #112) [source: msgraph]
- Clients must ignore unknown response fields and be ready for unknown values of open enumerations. [source: zalando] (#108) Fowler: "only take the elements you need, ignore anything you don't", and he warns that classes generated from a schema often break when a field is added. [source: fowler-tolerant]
- Unknown input fields: Zalando says they should be refused with 400 (#109), Azure that they must be. [source: zalando] [source: azure] FastAPI ignores unknown body fields and query parameters by default; `extra="forbid"` answers 422 and, for a body, adds `additionalProperties: false`. [observed: titel sent to a model with title; limt sent to a route with limit, and to a Query model] Zalando forbids that keyword (#111). [source: zalando]
- Version in the path: Google must (`v1`). [source: google-aip] (AIP-185) Zalando must not, and prefers no versions at all, then media types. [source: zalando] (#113 to #115) Azure must not, and requires `api-version` with a date. [source: azure] GitHub uses a dated header and defaults to 2022-11-28. [source: github-versions] Stripe has `/v1` and a dated version: monthly releases without breaking changes, and two a year that may have them. [source: stripe-versions] In 2017 it described keeping old versions alive by transforming responses backwards, version by version. [source: stripe-blog]
- Google's rules assume clients the producer cannot update; an API called only by its own team's clients "should carefully consider its own compatibility requirements". [source: google-aip] (AIP-180)
- RFC 9205 addresses the case of many separately run servers: clients and servers "evolve at different paces". For incompatible change it lists new link relations, media types or header fields; a first document can tell a client about a deployment. [source: rfc9205] (§1, §4.4.1, §4.16)

## Where this project departs from the subject

What is built follows the API design ([API](../api.md)). An unknown query
parameter gets 422 and not the 400 of Zalando, since FastAPI answers every
request that does not fit so.

## Not covered

- How openapi-typescript and openapi-fetch treat a `:verb` path, a merge-patch body or `readOnly`: a generated client against such a document would show it.
- Stripe's guide to expanding responses: a secret scanner blocked it; the API reference was read instead.
