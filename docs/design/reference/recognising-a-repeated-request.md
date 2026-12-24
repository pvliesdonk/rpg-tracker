---
type: Reference
title: Recognising a request that is sent again
description: Who resends an HTTP request without being asked, and how servers recognise the second one (a key per request, an identifier the client makes, a natural key or a precondition), what published APIs store, compare and answer, storing the key in the same SQLite database transaction as the write, and the Python packages for it.
subject_version: "RFC 9110; draft-ietf-httpapi-idempotency-key-header-09; Chromium 161.0.8219.4 (run) and 162.0.8234.0 (source); Firefox 164.0a1 (source); Traefik 3.8.3; FastAPI 0.168.3 on Starlette 1.11.2; Python 3.15.2 with SQLite 3.53.1"
valid_for: "RFC 9110; draft-09 of the Idempotency-Key header, which expires on 25 May 2027; the vendors' documentation as read on 22 December 2026"
generated:
  by: process:researching-references
  at: 2026-12-22T21:17:35+01:00
stale_after: 2027-05-25T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T21:22:53+01:00
  - by: process:researching-references
    at: 2026-12-22T21:43:16+01:00
status: stable
sources:
  - id: rfc9110
    title: "RFC 9110, HTTP Semantics (Internet Standard, June 2022; not updated or obsoleted)"
    resource: https://www.rfc-editor.org/rfc/rfc9110.html
    accessed: 2026-12-22
  - id: rfc5789
    title: "RFC 5789, PATCH Method for HTTP (Proposed Standard, March 2010)"
    resource: https://www.rfc-editor.org/rfc/rfc5789.html
    accessed: 2026-12-22
  - id: draft09
    title: "The Idempotency-Key HTTP Header Field, draft-ietf-httpapi-idempotency-key-header-09 (21 November 2026)"
    resource: https://www.ietf.org/archive/id/draft-ietf-httpapi-idempotency-key-header-09.txt
    accessed: 2026-12-22
  - id: datatracker
    title: "IETF Datatracker, status and history of the Idempotency-Key draft"
    resource: https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
    accessed: 2026-12-22
  - id: iana-fields
    title: "IANA, HTTP Field Name Registry (CSV)"
    resource: https://www.iana.org/assignments/http-fields/field-names.csv
    accessed: 2026-12-22
  - id: fetch
    title: "WHATWG Fetch Standard (repository head of 21 December 2026)"
    resource: https://fetch.spec.whatwg.org/
    accessed: 2026-12-22
  - id: chromium
    title: "Chromium main, version 162.0.8234.0, net/http/http_network_transaction.cc"
    resource: https://chromium.googlesource.com/chromium/src.git/+/5189656244e50fbf9de42848b35503512a681b2e/net/http/http_network_transaction.cc
    accessed: 2026-12-22
  - id: firefox
    title: "Firefox main, version 164.0a1, netwerk/protocol/http/nsHttpTransaction.cpp and nsHttpRequestHead.cpp"
    resource: https://github.com/mozilla-firefox/firefox/blob/a7e2219c438f305ad65f3a031d2b8b63f5e55a9c/netwerk/protocol/http/nsHttpTransaction.cpp
    accessed: 2026-12-22
  - id: firefox-prefs
    title: "Firefox main, modules/libpref/init/all.js"
    resource: https://github.com/mozilla-firefox/firefox/blob/a7e2219c438f305ad65f3a031d2b8b63f5e55a9c/modules/libpref/init/all.js
    accessed: 2026-12-22
  - id: go-http
    title: "Go 1.27.5, net/http transport.go and request.go"
    resource: https://github.com/golang/go/blob/go1.27.5/src/net/http/transport.go
    accessed: 2026-12-22
  - id: go-proxy
    title: "Go 1.27.5, net/http/httputil/reverseproxy.go"
    resource: https://github.com/golang/go/blob/go1.27.5/src/net/http/httputil/reverseproxy.go
    accessed: 2026-12-22
  - id: traefik-retry
    title: "Traefik 3.8.3, the Retry middleware: documentation"
    resource: https://github.com/traefik/traefik/blob/v3.8.3/docs/content/reference/routing-configuration/http/middlewares/retry.md
    accessed: 2026-12-22
  - id: traefik-src
    title: "Traefik 3.8.3, pkg/middlewares/retry/retry.go and pkg/proxy/httputil/proxy.go"
    resource: https://github.com/traefik/traefik/blob/v3.8.3/pkg/middlewares/retry/retry.go
    accessed: 2026-12-22
  - id: stripe-api
    title: "Stripe API reference, Idempotent requests"
    resource: https://docs.stripe.com/api/idempotent_requests
    accessed: 2026-12-22
  - id: stripe-errors
    title: "Stripe, Advanced error handling"
    resource: https://docs.stripe.com/error-low-level
    accessed: 2026-12-22
  - id: stripe-v2
    title: "Stripe, API v2 overview, Idempotency"
    resource: https://docs.stripe.com/api-v2-overview
    accessed: 2026-12-22
  - id: stripe-blog
    title: "Stripe engineering blog, Designing robust and predictable APIs with idempotency (22 February 2017)"
    resource: https://stripe.com/blog/idempotency
    accessed: 2026-12-22
  - id: brandur-keys
    title: "Brandur Leach, Implementing Stripe-like Idempotency Keys in Postgres (27 October 2017)"
    resource: https://brandur.org/idempotency-keys
    accessed: 2026-12-22
  - id: brandur-tx
    title: "Brandur Leach, on mapping HTTP requests to database transactions one to one"
    resource: https://brandur.org/http-transactions
    accessed: 2026-12-22
  - id: aip155
    title: "Google AIP-155, Request identification (Approved; changelog to 8 January 2024)"
    resource: https://google.aip.dev/155
    accessed: 2026-12-22
  - id: aip133
    title: "Google AIP-133, Standard methods: Create (changelog to 3 October 2025)"
    resource: https://google.aip.dev/133
    accessed: 2026-12-22
  - id: oasis
    title: "OASIS Repeatable Requests Version 1.0, Committee Specification 01 (7 July 2020)"
    resource: https://docs.oasis-open.org/odata/repeatable-requests/v1.0/cs01/repeatable-requests-v1.0-cs01.html
    accessed: 2026-12-22
  - id: azure
    title: "Microsoft Azure REST API Guidelines, vNext branch"
    resource: https://github.com/microsoft/api-guidelines/blob/1c58ca7f1eb51768cb4e21facd6ce0154ee4db64/azure/Guidelines.md
    accessed: 2026-12-22
  - id: aws-ec2
    title: "Amazon EC2 Developer Guide, Ensuring idempotency in Amazon EC2 API requests"
    resource: https://docs.aws.amazon.com/ec2/latest/devguide/ec2-api-idempotency.html
    accessed: 2026-12-22
  - id: aws-library
    title: "Amazon Builders' Library, Making retries safe with idempotent APIs"
    resource: https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/
    accessed: 2026-12-22
  - id: paypal
    title: "PayPal, Make idempotent REST API calls (last updated 25 November 2026)"
    resource: https://developer.paypal.com/reference/guidelines/idempotency/
    accessed: 2026-12-22
  - id: mcp-schema
    title: "Model Context Protocol, schema reference, version 2026-07-28"
    resource: https://modelcontextprotocol.io/specification/2026-07-28/schema
    accessed: 2026-12-22
  - id: webcrypto
    title: "W3C Web Cryptography API, Editor's Draft of 21 December 2026"
    resource: https://w3c.github.io/webcrypto/
    accessed: 2026-12-22
  - id: html-storage
    title: "WHATWG HTML Living Standard, Web storage (last updated 21 December 2026)"
    resource: https://html.spec.whatwg.org/multipage/webstorage.html
    accessed: 2026-12-22
  - id: storage
    title: "WHATWG Storage Standard"
    resource: https://storage.spec.whatwg.org/
    accessed: 2026-12-22
  - id: idemptx
    title: "idemptx 0.6.0, package metadata and source"
    resource: https://pypi.org/project/idemptx/0.6.0/
    accessed: 2026-12-22
  - id: idemkit
    title: "idemkit 1.0.2, package metadata and source"
    resource: https://pypi.org/project/idemkit/1.0.2/
    accessed: 2026-12-22
  - id: fastapi-idempotency
    title: "fastapi-idempotency 0.1.1, package metadata and source"
    resource: https://pypi.org/project/fastapi-idempotency/0.1.1/
    accessed: 2026-12-22
  - id: fastapi-idempotency-key
    title: "fastapi-idempotency-key 0.1.1, package metadata and source"
    resource: https://pypi.org/project/fastapi-idempotency-key/0.1.1/
    accessed: 2026-12-22
  - id: asgi-idempotency-header
    title: "asgi-idempotency-header 0.2.0, package metadata and source"
    resource: https://pypi.org/project/asgi-idempotency-header/0.2.0/
    accessed: 2026-12-22
  - id: tempest
    title: "tempest-fastapi-sdk 1.6.1, package metadata and source"
    resource: https://pypi.org/project/tempest-fastapi-sdk/1.6.1/
    accessed: 2026-12-22
---

# Recognising a request that is sent again

A client sends a write and gets no answer. It cannot tell whether the write happened, so it sends the request again, and a server that does not recognise the second one makes a thing twice or appends a text twice. This page records who resends, the ways a server can recognise the repeat, what published APIs promise, and what has to be stored.

"Key" below means a value the client makes once per intended write and sends with every attempt.

## Scope

- Covers: idempotent methods and automatic retries by browsers and proxies; the IETF `Idempotency-Key` draft; what Stripe, Google, Azure, AWS and PayPal document; identifiers made by the client; natural keys and preconditions as far as they meet a retry; the key and the write in one database transaction; a page reload between attempts; Python packages.
- Does not cover: refusing a write because the resource changed ([http-conditional-requests.md](http-conditional-requests.md)); the format of an error body ([http-api-errors.md](http-api-errors.md)); how SQLite and SQLAlchemy begin a database transaction ([python-sqlite-access.md](python-sqlite-access.md)) or report a broken constraint ([sqlite-constraints.md](sqlite-constraints.md)); how long a client waits between attempts.
- Depended on by: the API design of issue #391, `whatshisname.storage.changes`, which recognises a request, and `whatshisname.api.writes`, which makes its fingerprint.
- The scripts the observations name are scratch scripts, not kept in the repository; each claim says what its script did. They ran on Linux on 22 December 2026.

## Claims

### Idempotent methods, and who may retry

- A method is idempotent when "the intended effect on the server of multiple identical requests with that method is the same as the effect for a single such request": PUT, DELETE and the safe methods. A server may still log each request or keep a revision history for each. [source: rfc9110] (9.2.2)
- PATCH "is neither safe nor idempotent", though a PATCH request "can be issued in such a way as to be idempotent". [source: rfc5789] (2)
- POST is the method for "Creating a new resource that has yet to be identified by the origin server" and for "Appending data to a resource's existing representation(s)". [source: rfc9110] (9.3.3)
- After a communication failure an idempotent request can be repeated automatically, "though the response might differ". [source: rfc9110] (9.2.2)
- A client SHOULD NOT automatically retry another method "unless it has some means to know that the request semantics are actually idempotent, regardless of the method, or some means to detect that the original request was never applied". [source: rfc9110] (9.2.2)
- The same section records that some clients guess: they "might automatically retry a POST request if the underlying transport connection closed before any part of a response is received, particularly if an idle persistent connection was used". [source: rfc9110] (9.2.2)
- "A proxy MUST NOT automatically retry non-idempotent requests." [source: rfc9110] (9.2.2)

### What browsers do by themselves

- The Fetch Standard specifies a resend after a 421 answer. For a broken connection it leaves resending to the browser: it says neither when nor for which methods, only that a resend, "needed when the connection is timed out, for example", ends in a network error when a streamed body has been read beyond the browser's buffer. [source: fetch] (HTTP-network-or-cache fetch, HTTP-network fetch)
- **Chromium resends a POST by itself.** When a connection that had already served a request breaks before any response header arrives, Chromium sends the request again on another connection; the test is `connection_is_proven && !HasReceivedResponse()` and does not look at the method. [source: chromium] (`ShouldResendRequest`, `HandleIOError`)
- Observed so: a server read a whole POST on a reused connection, waited 0.5 seconds and closed. It then received the same POST a second time, and the page's `fetch` resolved with the second answer, 201, and no error. PATCH, PUT and GET did the same, for an orderly close and for a reset. On a fresh connection there was one request and `TypeError: Failed to fetch`. [observed: `drop_server.py` and `browser.mjs`, headless Chromium 161.0.8219.4 over HTTP/1.1 without TLS]
- So a server that has done the work can receive the request twice though the client's code sent it once. An `Idempotency-Key` header set by the page was the same on both. [observed: `browser_key.mjs`, the same Chromium]
- Firefox restarts a request when it has received nothing and either the method is safe, or nothing was sent, or the connection was reused; the last also covers POST. Its comment says the conditions must avoid duplicates that "could have dire consequences including repeated purchases, etc." It stops after `network.http.request.max-attempts`, 10. [source: firefox] [source: firefox-prefs] Read, not run.
- Safari: [unverified] Its HTTP stack (CFNetwork) is not public, and Playwright's WebKit did not start on the Linux host used. The same run, a POST on a reused connection that the server closes before answering, would show what WebKit's port does where it starts, and what Safari does on a real iPhone.

### What a proxy in between does

- Traefik's own Retry middleware acts only where it is configured. [source: traefik-retry] With it, a retry after a network error happens, for any method, only when no bytes were sent to the server yet; retries on a status code need the `status` option, and skip POST, PATCH and LOCK unless `retryNonIdempotentMethod` is set (default false). [source: traefik-src] [source: traefik-retry]
- Below that middleware, Traefik's proxy uses Go's reverse proxy and HTTP client. [source: traefik-src] That client resends by itself when a reused connection breaks, if the method is GET, HEAD, OPTIONS or TRACE, or if the request has an `Idempotency-Key` or `X-Idempotency-Key` header, and only if it has no body or one it can produce again. [source: go-http] Read in Go 1.27.5; which Go release built a given Traefik was not checked.
- Go's reverse proxy passes the incoming body on without a way to produce it again, and drops the body when its length is 0. [source: go-proxy] [source: go-http] (`GetBody`: "For server requests, it is unused") So a proxied POST with a body is not resent because of the header, and one with an empty body can be. This is an inference from the source; it was not run.

### The Idempotency-Key header draft

- It is a work in progress of the IETF's HTTPAPI working group, not an RFC. Version 09 is dated 21 November 2026 and expires on 25 May 2027; the first working-group version is from July 2021. [source: datatracker] [source: draft09]
- The document's header says "Standards Track"; Datatracker lists the intended status as "(None)" and the state as "WG Document". [source: draft09] [source: datatracker]
- The name is not in IANA's registry of HTTP fields as of 22 December 2026, where OASIS's four `Repeatability-` fields are listed as provisional. The draft asks for its registration. [source: iana-fields] [source: draft09] (3.1)
- **Format.** The value MUST be a Structured Field String, which is written in double quotes: `Idempotency-Key: "<a UUID>"`. [source: draft09] (2.1, 2.2) Stripe's example sends it without quotes. [source: stripe-api]
- **Uniqueness.** A key MUST NOT be reused with a different payload. A UUID or similar random value is RECOMMENDED; the resource MAY define what makes a key unique. [source: draft09] (2.2)
- **Fingerprint.** Optional: a resource MAY store a fingerprint of the payload, or of parts of it. Without one it "cannot detect a key reused with a different payload, and handles such a request as a duplicate". Different keys are different requests even when the payloads match. [source: draft09] (2.4)
- **Expiry.** No period is given. The resource SHOULD define an expiry policy and publish it. [source: draft09] (2.3)
- **Repeat after completion.** The resource SHOULD answer with "a response consistent with the request being completed according to the user's intent"; it need not be the stored one. [source: draft09] (2.6)
- **Refusals**, each a SHOULD: 400 when a required key is missing, 422 when the key was used with a different payload, 409 while the first request is still being processed. The examples use problem details (RFC 9457). [source: draft09] (2.7)
- **Security.** Guessable keys may let one client read another's stored answers. The draft recommends validating the key's format and looking it up together with something the server knows about the client. [source: draft09] (5)

### What published APIs document

| | Stripe v1 | Stripe v2 | Google AIP-155 | OASIS, used by Azure | AWS EC2 | PayPal |
| --- | --- | --- | --- | --- | --- | --- |
| Carried in | `Idempotency-Key` | `Idempotency-Key` | `request_id` field of the request | `Repeatability-Request-ID` and `Repeatability-First-Sent` | `ClientToken` parameter | `PayPal-Request-Id` |
| Format | up to 255 characters, UUID v4 suggested | UUID recommended | UUIDs should work, and may be the only format | a UUID MUST work; other forms optional | up to 64 ASCII characters | up to 38 characters, UUID |
| Scope | the account | the same API, within an account or sandbox | not stated | "globally unique for all time" | a Region, or an Availability Zone | each request and API call type |
| Kept | at least 24 hours | 30 days | "any reasonable timeframe" | the server's window; Azure: at least 5 minutes | not stated here | differs per API |
| Answer to a repeat | the stored status and body | an updated response | the earlier success, or the current state | the same answer, or the current state | success, perhaps with updated information | the current status |
| Different payload | error | not stated | not stated | 400: SHOULD for method, URI or headers, MAY for the body | `IdempotentParameterMismatch` | not stated |
| Failures remembered | yes, 500 included, once execution began | no, run again | not stated | the answer, or run again after a 4xx or 5xx | not stated | not stated |
| Source | [source: stripe-api] [source: stripe-errors] | [source: stripe-v2] | [source: aip155] | [source: oasis] [source: azure] | [source: aws-ec2] | [source: paypal] |

- Stripe v1 stores nothing when validation fails or when another request with the key is running, so those can be retried; the second case answers 409. A replayed answer carries `Idempotent-Replayed: true`. [source: stripe-api] [source: stripe-errors]
- AIP-155 says request IDs should be optional, and allows the current state when an identical answer is no longer possible, for example because the resource "has not only been created, but subsequently updated". [source: aip155]
- OASIS solves the expired key: with `Repeatability-First-Sent`, the server MUST answer 412 to a request first sent earlier than what it remembers. Without it, a server that has forgotten a key "would incorrectly execute the request again". [source: oasis] (3.1.2, 5) For occasionally-connected mobile devices it mentions keeping keys for 50 days, as an example. [source: oasis] (7)
- AWS weighed recognising repeats by a hash of the parameters and prefers a key: two equal requests may both be meant. It keeps an EC2 key for the life of the resource plus an interval. [source: aws-library]
- AWS also found that answering "already exists" to a repeat has no side effect on the server but leaves the caller unsure whether its own request made the resource, so it returns an answer with the same meaning as the first. A late repeat for a deleted resource gets that too. [source: aws-library]
- MCP lets a tool declare `idempotentHint`: "calling the tool repeatedly with the same arguments will have no additional effect on its environment". The default is false. [source: mcp-schema]

### The client makes the new resource's identifier

[Decision 0010](../../decisions/0010-identifiers-and-moments.md) has the server make identifiers, and names a client that has to make them as a reason to revisit. More guidelines are in [http-api-design-guides.md](http-api-design-guides.md).

- PUT "presumes that the user agent knows which target resource is desired". A service that selects the URI on behalf of the client SHOULD use POST. [source: rfc9110] (9.3.4)
- A PUT that creates MUST answer 201; one that replaces MUST answer 200 or 204. [source: rfc9110] (9.3.4) So a repeated PUT can get a different status from the first.
- Azure: services SHOULD create with PUT or PATCH, which "are easy to implement, allow the customer to name their own resource, and are idempotent"; they MAY use POST, but must make it idempotent. [source: azure]
- AIP-133: an API must let the user choose the ID on the management plane and should on the data plane. A second create with the same ID must fail with `ALREADY_EXISTS`; for idempotency it refers to AIP-155. [source: aip133] So in Google's model an ID chosen by the client prevents the duplicate but does not by itself give the repeat a success.
- An identifier in the request names a new resource. It does not mark an append to a resource that exists. This follows from the definitions; no source read discusses it.

### Natural keys and preconditions

- A natural key makes the create idempotent without a separate value: `PUT /users?email=...` answers 201 the first time and 200 after. [source: brandur-tx] It fits only where two equal requests can never both be meant; compare AWS on hashes above.
- A key can also be derived from an object the user already has, "like the ID of a shopping cart", against double submissions. [source: stripe-errors]
- `If-None-Match: *` prevents a second create at a URI the client knows: the server MUST NOT perform the method and MUST answer 412. [source: rfc9110] (13.1.2)
- A precondition such as "only if X is still the latest" stops the second effect, but the repeat is then refused although the first attempt succeeded. RFC 9110 allows a 2xx when an `If-Match` change appears to have been applied already, with a warning for resources that several users change alike; [http-conditional-requests.md](http-conditional-requests.md) has the details. [source: rfc9110] (13.1.1)
- OASIS names this as the difference between its keys and an ETag: "It is important for a repeated request to return with success if the original request actually succeeded, rather than a failure due to a conflict detected on the repeated execution." [source: oasis] (5)

### The key and the write in one database transaction

- AWS: recording the key and all changes "must meet the properties for an atomic, consistent, isolated, and durable (ACID) operation", or the server could record the key without the resource, or the resource without the key. [source: aws-library]
- OASIS: whether a request was seen "should be transactionally consistent with the mutating effects of the request"; a request that was rolled back need not be remembered. [source: oasis] (5)
- Stripe's blog: if the failed attempt "was successfully rolled back by way of an ACID database, it'll be safe to retry it wholesale". [source: stripe-blog]
- Brandur Leach's design in several steps with locks is for requests that change another system too. For an endpoint that changes only its own database he calls one database transaction per request "far easier and less complicated". [source: brandur-keys] This is one engineer's article, not Stripe's documentation.
- Observed in SQLite, with the key's row and the write in one database transaction begun with `BEGIN IMMEDIATE`: a failure before COMMIT left neither; the retry wrote once; the next retry found the key. A second request with the same key, started while the first was running, waited 0.43 seconds at `BEGIN IMMEDIATE` and then found the key, so it needed no "in progress" state. That holds only within the busy timeout, 5 seconds in the run; past it the second request fails with `SQLITE_BUSY` ([python-sqlite-access.md](python-sqlite-access.md)). [observed: `sqlite_key.py`, Python 3.15.2, SQLite 3.53.1, WAL] [pins: tests/storage/test_entities.py::test_one_request_that_arrives_twice_at_once_adds_one_entity]
- Without the lookup, the primary key on (user, key) raised `IntegrityError` and the rollback undid the append. Another user's equal key was accepted. [observed: the same run]
- With two database transactions and a stop between them, committing the write first made the retry append twice; committing the key first made the retry report success for an append that never happened. [observed: the same run]
- In FastAPI, both a `def` and an `async def` route ran to their end after the client had closed the connection. [observed: `disconnect.py`, FastAPI 0.168.3, uvicorn 0.58.0]

### What must be stored to answer a repeat

- To replay the first answer: the key, whose it is, and the status code and body. [source: stripe-api] (status and body) [source: brandur-keys] (its table, unique on user and key, with method, path and parameters as well)
- To answer with the current state: the key and which resource it made are enough, since AIP-155, OASIS and PayPal allow the current state. The minimum is an inference; the permission is theirs. [source: aip155] [source: oasis] [source: paypal]
- To detect a key reused for something else: the parameters, which AWS stores, or a fingerprint. [source: aws-library] [source: draft09] (2.4)
- Keys are not an archive. Leach suggests deleting them after about 72 hours, so that a failure on a Friday can still be completed on Monday. [source: brandur-keys]

### FastAPI and the header

- A parameter `idempotency_key: Annotated[str, Header()]` receives the raw value: with the draft's quotes, the quotes are part of the string. Typed as `uuid.UUID`, the bare form is accepted and the quoted form gets a 422. [observed: `fastapi_header.py`, FastAPI 0.168.3, Starlette 1.11.2]
- A missing required header gets FastAPI's 422, not the draft's 400. In the OpenAPI document it is a parameter with `in: header`, `name: idempotency-key` and `required: true`. [observed: the same run] How the client sends a header is in [openapi-typescript-client.md](openapi-typescript-client.md).

### A page reload between attempts

- `crypto.randomUUID()` makes a version 4 UUID and exists only in secure contexts; `crypto.getRandomValues()` has no such limit. [source: webcrypto] (10, 10.1.2) On `http://127.0.0.1` it was there; on plain HTTP under another host name it was `undefined`, while `getRandomValues` worked. [observed: `browser.mjs`, Chromium 161.0.8219.4]
- A key held in a variable is lost on reload; one in `sessionStorage` or `localStorage` was still there. [observed: the same run]
- `sessionStorage` belongs to one tab and is cleared when the tab closes; `localStorage` is shared by all windows of the site and outlives them. [source: storage] (4, 7.1) [source: html-storage] (12.1)
- Stripe tells clients that retry across restarts to "generate and persist a key for the operation and supply it to every attempt". [source: stripe-errors] The text to resend has to survive as well, or there is nothing to repeat.

### Python packages for FastAPI and Starlette

Read from the published wheels and PyPI on 22 December 2026; none was run. Two packages with a single release each (`ichido`, `pyidempotent`) are left out.

| Package | Latest release | Releases | Where keys are kept |
| --- | --- | --- | --- |
| `idemptx` [source: idemptx] | 0.6.0, 19 December 2026 | 15 since March 2025 | Redis or memory |
| `idemkit` [source: idemkit] | 1.0.2, 9 August 2026 | 5 since July 2026 | Redis, PostgreSQL, MongoDB, DynamoDB or memory |
| `fastapi-idempotency` [source: fastapi-idempotency] | 0.1.1, 23 September 2026 | 2 since September 2026 | Tortoise ORM or memory |
| `fastapi-idempotency-key` [source: fastapi-idempotency-key] | 0.1.1, 3 October 2026 | 2 since October 2026 | SQLite, Redis or memory |
| `tempest-fastapi-sdk` [source: tempest], a whole toolkit | 1.6.1, 22 December 2026 | 433 since May 2026 | Redis or memory |
| `asgi-idempotency-header` [source: asgi-idempotency-header] | 0.2.0, 31 August 2022 | 4 since October 2021 | Redis or memory |

- In none of the six did the source show a way to store the key in the application's own database transaction. They wrap the route: look up or claim the key, run the route, then store the answer. [source: idemptx] [source: idemkit] [source: fastapi-idempotency] [source: fastapi-idempotency-key] [source: tempest] [source: asgi-idempotency-header]
- The one with SQLite opens its own connection through `aiosqlite`, commits the claim before the route runs and commits the answer after it. [source: fastapi-idempotency-key] (`backends/sqlite.py`, `middleware.py`) A stop between the route's commit and the second one leaves the key marked as in progress, so a repeat is refused until the claim expires, by default after 24 hours. This follows from the source; it was not run.
- `fastapi-idempotency` says it cannot make a database write atomic with its own bookkeeping "unless they share the same transaction", and for that advises writing "the idempotency record in the same database transaction as the charge", "rather than relying on a generic HTTP layer". [source: fastapi-idempotency] (README)

## Where this project departs from the subject

The value a request carries is on the row of the change it makes, in one database transaction with the write, and not in a table of its own ([Storage](../storage.md), A request that arrives twice). The [capture flow](../../superpowers/specs/2026-12-20-capture-flow.md), section 5, already decides that a retry never doubles. Decision [0010](../../decisions/0010-identifiers-and-moments.md) has the server make every thing's identifier, where Azure and AIP-133 prefer that the client can choose it.

## Not covered

- Safari, and Firefox in a run (above). Native HTTP stacks on iOS and Android: whether they resend a POST, to be read when the native app is designed.
- Resending over HTTP/2 and HTTP/3: Chromium's source has further reasons there, such as a refused stream; the run used HTTP/1.1 only. A run through Traefik with TLS would settle it.
- How Stripe itself stores keys, and in which database transaction: its documentation does not say.
- PayPal's retention per API, and EC2's in hours: neither page read gives them.
