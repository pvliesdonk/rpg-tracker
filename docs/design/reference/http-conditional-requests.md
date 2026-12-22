---
type: Reference
title: Refusing a write when the resource changed since it was read
description: HTTP's conditional requests (ETag, If-Match, 412, 428) and the version-token alternatives that prevent lost updates, what reverse proxies do to an entity tag, how fine a token can be, and what FastAPI, openapi-typescript and openapi-fetch make of them.
subject_version: "RFC 9110 and RFC 6585; FastAPI 0.168.3 on Starlette 1.11.2; openapi-typescript 7.13.0, openapi-fetch 0.17.0; Traefik 3.7.13 (run) and 3.8.3 (source)"
valid_for: "RFC 9110; FastAPI 0.168.x; openapi-typescript 7.x; Traefik 3.7 and 3.8"
generated:
  by: process:researching-references
  at: 2026-12-22T21:13:34+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T21:39:02+01:00
status: stable
sources:
  - id: rfc9110
    title: "RFC 9110, HTTP Semantics (Internet Standard, June 2022; no erratum on the sections cited)"
    resource: https://www.rfc-editor.org/rfc/rfc9110.html
    accessed: 2026-12-22
  - id: rfc6585
    title: "RFC 6585, Additional HTTP Status Codes (Proposed Standard, April 2012)"
    resource: https://www.rfc-editor.org/rfc/rfc6585.html
    accessed: 2026-12-22
  - id: rfc5789
    title: "RFC 5789, PATCH Method for HTTP (Proposed Standard, March 2010)"
    resource: https://www.rfc-editor.org/rfc/rfc5789.html
    accessed: 2026-12-22
  - id: rfc6902
    title: "RFC 6902, JavaScript Object Notation (JSON) Patch (Proposed Standard, April 2013)"
    resource: https://www.rfc-editor.org/rfc/rfc6902.html
    accessed: 2026-12-22
  - id: rfc7644
    title: "RFC 7644, SCIM Protocol (Proposed Standard, September 2015; updated by RFC 9865 and RFC 9967, neither of which changes section 3.14)"
    resource: https://www.rfc-editor.org/rfc/rfc7644.html
    accessed: 2026-12-22
  - id: fetch
    title: "WHATWG Fetch Living Standard (last updated 21 December 2026)"
    resource: https://fetch.spec.whatwg.org/
    accessed: 2026-12-22
  - id: oas
    title: "OpenAPI Specification 3.1.0 (the version FastAPI declares)"
    resource: https://spec.openapis.org/oas/v3.1.0.html
    accessed: 2026-12-22
  - id: aip154
    title: "Google AIP-154, Resource freshness validation (approved)"
    resource: https://google.aip.dev/154
    accessed: 2026-12-22
  - id: aip134
    title: "Google AIP-134, Standard methods: Update"
    resource: https://google.aip.dev/134
    accessed: 2026-12-22
  - id: rpc-code
    title: "googleapis, google/rpc/code.proto (HTTP mapping of the error codes)"
    resource: https://github.com/googleapis/googleapis/blob/master/google/rpc/code.proto
    accessed: 2026-12-22
  - id: k8s-conventions
    title: "Kubernetes API conventions (kubernetes/community, main)"
    resource: https://github.com/kubernetes/community/blob/main/contributors/devel/sig-architecture/api-conventions.md
    accessed: 2026-12-22
  - id: k8s-concepts
    title: "Kubernetes documentation, Kubernetes API Concepts"
    resource: https://kubernetes.io/docs/reference/using-api/api-concepts/
    accessed: 2026-12-22
  - id: k8s-ssa
    title: "Kubernetes documentation, Server-Side Apply"
    resource: https://kubernetes.io/docs/reference/using-api/server-side-apply/
    accessed: 2026-12-22
  - id: azure
    title: "Microsoft Azure REST API Guidelines (microsoft/api-guidelines, vNext)"
    resource: https://github.com/microsoft/api-guidelines/blob/vNext/azure/Guidelines.md
    accessed: 2026-12-22
  - id: zalando
    title: "Zalando RESTful API Guidelines (repository at 53e2970, 9 December 2026)"
    resource: https://opensource.zalando.com/restful-api-guidelines/
    accessed: 2026-12-22
  - id: odata
    title: "OData Version 4.02 Part 1: Protocol (Committee Specification 01, 20 October 2026); the 4.01 OASIS Standard has the same rules"
    resource: https://docs.oasis-open.org/odata/odata/v4.02/odata-v4.02-part1-protocol.html
    accessed: 2026-12-22
  - id: couchdb
    title: "Apache CouchDB 3.5 documentation, /{db}/{docid}"
    resource: https://docs.couchdb.org/en/stable/api/document/common.html
    accessed: 2026-12-22
  - id: mediawiki
    title: "MediaWiki, API:Edit"
    resource: https://www.mediawiki.org/wiki/API:Edit
    accessed: 2026-12-22
  - id: gdocs
    title: "Google Docs API, documents.batchUpdate (WriteControl)"
    resource: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/batchUpdate
    accessed: 2026-12-22
  - id: traefik-docs
    title: "Traefik documentation, Compress middleware"
    resource: https://github.com/traefik/traefik/blob/master/docs/content/reference/routing-configuration/http/middlewares/compress.md
    accessed: 2026-12-22
  - id: traefik-src
    title: "Traefik source at v3.8.3 and v3.7.13, pkg/middlewares/compress/"
    resource: https://github.com/traefik/traefik/tree/v3.8.3/pkg/middlewares/compress
    accessed: 2026-12-22
  - id: gzhttp-src
    title: "klauspost/compress source, gzhttp/compress.go at v1.20.4 (required by Traefik 3.8.3) and v1.19.1 (by 3.7.13)"
    resource: https://github.com/klauspost/compress/blob/v1.20.4/gzhttp/compress.go
    accessed: 2026-12-22
  - id: nginx-src
    title: "nginx source at release-1.31.11, ngx_http_gzip_filter_module.c and ngx_http_core_module.c (ngx_http_weak_etag)"
    resource: https://github.com/nginx/nginx/blob/release-1.31.11/src/http/ngx_http_core_module.c
    accessed: 2026-12-22
  - id: caddy-src
    title: "Caddy source at v2.11.9, modules/caddyhttp/encode/encode.go"
    resource: https://github.com/caddyserver/caddy/blob/v2.11.9/modules/caddyhttp/encode/encode.go
    accessed: 2026-12-22
  - id: apache-deflate
    title: "Apache HTTP Server 2.4 documentation, mod_deflate"
    resource: https://httpd.apache.org/docs/2.4/mod/mod_deflate.html
    accessed: 2026-12-22
  - id: fa-header
    title: "FastAPI docs at 0.168.3, Header Parameters"
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/tutorial/header-params.md
    accessed: 2026-12-22
  - id: fa-responses
    title: "FastAPI docs at 0.168.3, Additional Responses in OpenAPI"
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/advanced/additional-responses.md
    accessed: 2026-12-22
  - id: starlette-src
    title: "Starlette 1.11.2 source as installed from uv.lock, staticfiles.py and responses.py"
    resource: https://github.com/Kludex/starlette/blob/1.11.2/starlette/staticfiles.py
    accessed: 2026-12-22
---

# Refusing a write when the resource changed since it was read

Two users read one text, both change it, and the second save silently
undoes the first: HTTP's documents call this the "lost update" problem. This
page records how HTTP itself refuses the second save, what other published
APIs do instead, what a reverse proxy can do to the token involved, and what
this project's server and client libraries provide.

## Scope

- Covers: entity tags, `If-Match`, `If-Unmodified-Since`, `If-None-Match: *`, 412, 428 and 409; what a refusal may carry; a repeated write; compression at a proxy; version tokens in a body; one token per resource or finer; FastAPI, openapi-typescript and openapi-fetch.
- Does not cover: caching with `If-None-Match` on reads; `Idempotency-Key`; the format of an error body in general; how the server compares and writes in one database transaction ([database-commit-order.md](database-commit-order.md), [python-sqlite-access.md](python-sqlite-access.md)).
- Depended on by: the API design of issue #391. Nothing is built yet, so no claim has a pin.

## Claims

### Entity tags, strong and weak

- An entity tag is an opaque quoted string, quotes included; a prefix `W/` marks it weak, and without it the tag is strong. [source: rfc9110] (8.8.3)
- A strong validator changes whenever the content of a 200 answer to GET would observably change, and is unique across all versions of all representations of one resource over time; two resources may use the same value. A tag that does not meet this MUST be marked weak. [source: rfc9110] (8.8.1, 8.8.3)
- A revision number, a collision-resistant hash of the content, or a timestamp finer than a second are the RFC's own examples of how to make one. A client need not know which. [source: rfc9110] (8.8.3.1)
- Strong comparison needs both tags strong and equal character by character, so `W/"1"` does not match `W/"1"`; weak comparison ignores the prefix. [source: rfc9110] (8.8.3.2, Table 3)
- Compression makes another representation: a strong tag for the gzip form has to differ from the one for the plain form, and one tag sent for both is by definition weak. [source: rfc9110] (8.8.1, 8.8.3.3)
- HTTP dates have one-second resolution, and `Last-Modified` is implicitly weak unless it can be shown that nothing changed twice in that second. [source: rfc9110] (8.8.2.2, 8.8.3)

### What the server must do with a precondition

- `If-Match` holds one or more entity tags, or `*` for "any current representation". The server MUST use strong comparison. [source: rfc9110] (13.1.1)
- An origin server MUST evaluate a received `If-Match` before performing the method, and MUST NOT perform the method when it is false. [source: rfc9110] (13.1.1)
- Evaluation comes after the normal request checks and "just before it would process the request content (if any) or perform the action". When the same request without the condition would have failed with something other than a 2xx or 412 before the content is processed, the server MUST ignore the precondition; so a 401, 403 or 404 comes before a 412. [source: rfc9110] (13.2.1)
- `If-Unmodified-Since` does the same with a date, for a client that has no entity tag. It MUST be ignored beside `If-Match`, when its date is invalid, and when the resource has no modification date. [source: rfc9110] (13.1.4)
- A false `If-Match` gives 412 "unless it can be determined that the state-changing request has already succeeded". [source: rfc9110] (13.2.2) Section 13.1.1 words the 412 as a MAY, beside a MAY for the 2xx below.
- Only the origin server has to act on `If-Match`: a cache or intermediary MAY ignore it, and one that is neither origin nor cache MUST forward it. [source: rfc9110] (13.1.1, 13.2.1)
- RFC 9110 does not require a client to send a condition. A server that insists answers 428 Precondition Required, whose body SHOULD explain how to resubmit, and which a cache MUST NOT store. [source: rfc6585] (3) The code is optional, and "clients cannot rely upon its use to prevent 'lost update' conflicts". [source: rfc6585] (7.1)
- `If-None-Match: *` on a PUT makes it create-only: when a current representation exists the server MUST NOT perform the method and MUST answer 412. [source: rfc9110] (13.1.2) This needs a URL the client chose: a service that picks the URL itself SHOULD use POST [source: rfc9110] (9.3.4), and the condition would then be about the URL posted to.
- For PATCH, RFC 5789 says clients SHOULD use a conditional request when the patch needs a known base, and gives a strong ETag in `If-Match` as the example. A patch that needs no base, "e.g., appending text lines to log files", does not need the same care. [source: rfc5789] (2)

### 412 or 409, and what the refusal may carry

- 412 means a condition in the request's header fields was false. [source: rfc9110] (15.5.13) 409 means a conflict with the current state of the resource, "where the user might be able to resolve the conflict and resubmit the request". [source: rfc9110] (15.5.10)
- RFC 5789 divides them the same way: 412 "is most helpful" when `If-Match` or `If-Unmodified-Since` failed, but "makes no sense if there was no precondition on the request"; without one the server can answer 409. [source: rfc5789] (2.2)
- A 409 SHOULD carry "enough information for a user to recognize the source of the conflict", and for a versioned resource "would likely contain information useful for merging the differences based on the revision history". [source: rfc9110] (15.5.10)
- For 412 the RFC has no such text, only the rule for every 4xx: the server SHOULD send a representation explaining the error, and user agents SHOULD display it. [source: rfc9110] (15.5, 15.5.13) Nothing found forbids putting the current text in it.
- The content of an error answer is not by itself identified as a representation of the resource; a `Content-Location` equal to the target URI says that it is. [source: rfc9110] (6.4.2) The field's own section spells this out for 2xx answers only. [source: rfc9110] (8.7)
- `ETag` is defined as the current entity tag of the selected representation "as determined at the conclusion of handling the request", with no list of permitted statuses. [source: rfc9110] (8.8.3) Whether a 412 is meant to carry the current tag is not stated; the RFC speaks of validators only in answers to safe requests and in successful answers to state-changing ones. [source: rfc9110] (8.8)
- Published practice on the body differs. Azure: the 412 body SHOULD be the resource "that was passed along with the request", so the sender's text and not the current one. [source: azure] (table under Conditional Request behavior) Kubernetes: after a 409 the client GETs again, reapplies its change and resubmits. [source: k8s-conventions] (Concurrency Control and Consistency) No guideline read for this page has the refusal return both texts.

### After a successful write, and when a write is repeated

- In a successful answer to a state-changing request, validator fields describe the new representation. [source: rfc9110] (8.8) So the next save can use the tag from the previous one without a GET.
- PUT has an exception: the server MUST NOT send an `ETag` in a successful answer unless it stored the content without any transformation, so that the client knows that what it holds is what was stored. [source: rfc9110] (9.3.4) The rule names PUT only. RFC 5789's example of a PATCH answer carries the new `ETag`. [source: rfc5789] (2.1)
- When a write took effect but its answer was lost, repeating it with the old tag makes `If-Match` false. The server MAY then answer 2xx if the change "appears to have already been applied", including when another user made an equal change. [source: rfc9110] (13.1.1)
- The same section warns against this for resources where similar but independent writes matter, such as a counter: there a server is "better off being stringent in sending 412". It adds that leaving `ETag` out of such a success may prompt the client to GET. [source: rfc9110] (13.1.1)
- Azure advises a hash over a version number for this reason: with a number, "a subsequent identical update will be seen as a conflict even though the retried request is attempting to make the same update". [source: azure] (Computing ETags) How a hash avoids that is not said: the first write changes it too, so the server must still compare the outcome. [unverified] An Azure implementation would settle it.
- A hash of only the content returns to an earlier value when a text is changed and changed back, so a client that read the first version is not refused. A revision number does not. [unverified] Reasoned from the definitions; no source read discusses it.

### What a reverse proxy does to an entity tag

- A proxy MAY transform content unless the answer says `Cache-Control: no-transform`, in which case it MUST NOT. It SHOULD NOT modify fields about the resource's state or the representation unless the field's definition allows it or privacy or security needs it. [source: rfc9110] (7.7)
- Traefik compresses only where its `compress` middleware is configured, only when the request has `Accept-Encoding` (unless `defaultEncoding` is set), and by default only bodies of at least 1024 bytes. [source: traefik-docs]
- Traefik leaves the tag as it is. Its Brotli and Zstandard code never touches `ETag` [source: traefik-src] (compression_handler.go), and its gzip handler is built without the library's `SuffixETag` and `DropETag` options, without which that library leaves the tag alone. [source: traefik-src] (compress.go, newGzipHandler) [source: gzhttp-src]
- Through Traefik 3.7.13 with `compress: {}`, an answer with `ETag: "3"` came back as `"3"` under gzip, br, zstd and no encoding; `If-Match` reached the server unchanged, and a compressed 412 kept its status and tag. [observed: Starlette behind the traefik 3.7.13 image, curl with each Accept-Encoding, 5000- and 500-byte bodies]
- So `If-Match` works through Traefik, while the compressed and plain forms share one strong tag, which RFC 9110 says they should not (above).
- nginx's gzip filter turns a strong tag into a weak one, and drops a tag that does not start with a quote. [source: nginx-src] (ngx_http_weak_etag) Behind nginx 1.31.5 `"3"` became `W/"3"` on a gzipped GET, and the `"4"` of a gzipped 200 to PATCH became `W/"4"`; answers below the size limit or without gzip kept the strong tag. [observed: the same server behind the nginx 1.31.5 image with gzip on, gzip_proxied any, gzip_types application/json]
- A client that sends such a weakened tag back as received fails strong comparison: `If-Match: W/"3"` got 412 from a server that compared with `"3"`, though nothing had changed. [observed: the same run, a PATCH with each form of the tag]
- Caddy's `encode` appends the encoding, `"3"` to `"3-gzip"`, and removes the suffix again from `If-None-Match` on the next request. The file has no such step for `If-Match`. [source: caddy-src] That an `If-Match` then fails at the server is [unverified]; running Caddy in front of the same server would settle it.
- Apache's mod_deflate also appends a suffix by default. [source: apache-deflate] (DeflateAlterETag)
- Starlette's own `GZipMiddleware` leaves the tag unchanged and adds `Vary: Accept-Encoding`. [observed: Starlette 1.11.2, a 5000-byte JSON answer with ETag "3"]
- Two published protocols accept weak tags for writes. OData requires weak comparison in `If-Match` when the tag depends only on the state of the data and not on its representation, "because it is sufficient to prevent accidental overwrites", and calls that "a deviation from RFC9110". [source: odata] (Header If-Match) SCIM's own example sends `If-Match: W/"e180ee84f0671b1"`. [source: rfc7644] (3.14)
- A token inside a JSON body is out of reach of these changes to the `ETag` field: a content coding is undone "without loss of information". [source: rfc9110] (8.4.1)

### A version token in the body, and who answers what

| API | Token | Sent back in | When it does not match | When it is missing |
| --- | --- | --- | --- | --- |
| Google AIP-154 | `etag` field of the resource | the same field, or a field of the request for a delete | `ABORTED` (HTTP 409) | SHOULD be allowed; MAY be refused with `INVALID_ARGUMENT` (400) |
| Kubernetes | `metadata.resourceVersion` | the same field in a PUT or PATCH | 409 | no check, by inference; sending it is "the client's responsibility" |
| Azure | `ETag` header, and an `etag` field per item of a collection | `If-Match` | 412 | not stated |
| OData | `ETag` header, optionally in the body too | `If-Match` | 412 | 428 where the resource requires a tag |
| CouchDB | `_rev` | the body, a `rev` query parameter, or `If-Match` | 409, for all three | 409 for an existing document |
| Google Docs | revision ID | `writeControl.requiredRevisionId` | 400 | applied to the latest revision |
| MediaWiki | revision id or timestamp | `baserevid`, `basetimestamp` | error code `editconflict` | not documented on the page read |

- Google: [source: aip154] [source: rpc-code].
- Kubernetes: [source: k8s-conventions] (Concurrency Control and Consistency; the check is described for "if resourceVersion is included") [source: k8s-concepts] (Updates to existing resources). Clients MUST treat the value as opaque. [source: k8s-conventions]
- Azure: [source: azure]. OData: [source: odata]. CouchDB: [source: couchdb]. Google Docs: [source: gdocs]. MediaWiki: [source: mediawiki].
- Zalando compares four ways: `ETag` with `If-Match` (an extra GET per item after reading a list), an `etag` field per item sent back in `If-Match`, a version number in the body (409), and dates (needs clocks in step). It suggests the second or the last. [source: zalando] (Optimistic locking in RESTful APIs)
- An `ETag` header describes one selected representation, so a list's header cannot give each item's tag; that is why these guidelines repeat the tag in the items. [source: rfc9110] (8.8.3) [source: zalando]

### One token per resource, or finer

- HTTP has one entity tag per selected representation and no notion of a field. [source: rfc9110] (8.8.3) With one tag, a change to a title makes a pending change to the summary fail.
- Google keeps it so for partial updates: the list of fields being updated "does not affect the behavior of the `etag` field". [source: aip134] (Etags)
- Kubernetes describes the same case, two clients that each set another field: without the token one change can be lost, with it one PUT fails. [source: k8s-conventions] (Concurrency Control and Consistency)
- A partial update that names only the changed fields needs no refusal when the other change was to another field: Kubernetes says of JSON Patch that the change "can happen right away even if there are frequent changes to unrelated fields", and that a whole-object PUT is the one that suffers from contention on fields "that you're not trying to edit". Two changes to one field can still lose one; it advises the token or a test condition for that. [source: k8s-concepts] (Choosing an update mechanism)
- Ways to be finer that are documented:
  - Give the part its own URL. Each resource has its own validator. [source: rfc9110] (8.8)
  - Send the old value. JSON Patch's `test` operation compares one location with a given value, and a failed test means that none of the patch is applied. [source: rfc6902] (4.6, 5) The token is then the text the user started from, and no version is needed.
  - Track who set each field. Kubernetes' Server-Side Apply refuses a change to a field another manager owns unless forced; the owner is a named manager, such as a controller, not a version. [source: k8s-ssa] (Conflicts)
  - Merge on the server. Google Docs' `targetRevisionId` applies the write on top of collaborators' later changes, "with the Docs server resolving conflicting changes". [source: gdocs]
- No guideline read for this page documents a separate version token for each field of one resource.

### What FastAPI and Starlette provide

- Nothing evaluates `If-Match`: neither package's source mentions it, and the only conditional handling is `If-None-Match` and `If-Modified-Since` in `StaticFiles` and `If-Range` in `FileResponse`. [source: starlette-src] [observed: a search of the installed Starlette 1.11.2 and FastAPI 0.168.3 for etag, if-match, 412 and 428] The constants `HTTP_412_PRECONDITION_FAILED` and `HTTP_428_PRECONDITION_REQUIRED` exist.
- An API route that sets an `ETag` still answers 200 to a matching `If-None-Match`. [observed: TestClient on FastAPI 0.168.3]
- A `Header()` parameter named `if_match` reads `If-Match`, since underscores become hyphens. [source: fa-header] The description then shows `if-match`; `Header(alias="If-Match")` shows `If-Match`. [observed: app.openapi() on FastAPI 0.168.3]
- The value arrives as raw text, quotes and `W/` included. A comma-separated list is one string, not split. Of two `If-Match` lines a `str` parameter gets the first; a `list[str]` parameter gets one item per line, still not split at commas. [observed: TestClient on FastAPI 0.168.3]
- A missing required header gives FastAPI's 422, with `"loc": ["header", "If-Match"]` and `"type": "missing"`, not 428. An empty header passes as an empty string. [observed: TestClient on FastAPI 0.168.3]
- Two ways to answer 428 worked. A handler for `RequestValidationError` that looks for the missing header keeps the parameter required. An optional parameter whose dependency raises 428 works too, but the description then calls it optional. Either 428 has to be added to the description by hand. [observed: TestClient and app.openapi() on FastAPI 0.168.3]
- Compared in the route function, a stale tag with an invalid body gives 422, not 412, because the function never runs. Compared in a dependency, it gives 412. A body that is not JSON gives 422 in both cases. [observed: TestClient on FastAPI 0.168.3] RFC 9110 puts evaluation "just before" the content is processed (13.2.1, above).
- `HTTPException(412, detail={...}, headers={"ETag": ...})` sends the header and the object. [observed: TestClient on FastAPI 0.168.3]

### In the API description and the generated client

- A required header becomes a parameter with `in: header` and `required: true`. [observed: app.openapi() on FastAPI 0.168.3] OpenAPI ignores header parameters named `Accept`, `Content-Type` and `Authorization` only, so `If-Match` counts. [source: oas] (Parameter Object)
- FastAPI does not document a response header that the code sets. It has to be written in `responses={200: {"headers": {"ETag": {...}}}}`, and is merged with the generated 200. [source: fa-responses] [observed: app.openapi() for a route with and one without the entry, both setting the header, on FastAPI 0.168.3]
- `responses={412: {"model": Changed}}` describes the refusal's body; the 422 stays in the description beside it. The body actually raised is not checked against that model. [source: fa-responses] [observed: an HTTPException with another shape was sent as it was, FastAPI 0.168.3]
- openapi-typescript types the required header as `header: { "If-Match": string }`, and an optional one as `header?: { "if-match"?: string | null }`. [observed: openapi-typescript 7.13.0 on that description]
- With openapi-fetch, a call that leaves out the required header fails the type check (`Property 'header' is missing`); one that leaves out an optional header compiles. [observed: tsc 6.0.3 in strict mode with openapi-fetch 0.17.0]
- A documented `ETag` is typed under `responses[200].headers`, but openapi-fetch's result has no typed headers: the client reads `response.headers.get('ETag')`, a `string | null`. [observed: tsc 6.0.3 with openapi-fetch 0.17.0] A token in the body is a typed field like any other.
- `error` is a union of the bodies of all documented error statuses. A field that only the 412 body has cannot be read before the union is narrowed; a check of `response.status` does not narrow it, `'current' in error` does. [observed: tsc 6.0.3 with openapi-fetch 0.17.0, a 412 model with a field named current beside the generated 422]
- The header value passes through openapi-fetch unchanged, quotes included. [observed: openapi-fetch 0.17.0 on Node 26.15.1 with a substitute fetch] A browser's `fetch` then leaves the HTTP cache out of that call (`no-store`). [source: fetch] (HTTP-network-or-cache fetch)

## Where this project departs from the subject

Nothing is built, so nothing departs. The capture flow already decides that
a correction is refused when the text changed, that the user then sees both
texts, and that adding to an entry never conflicts
([capture flow](../../superpowers/specs/2026-12-20-capture-flow.md), section 2).

## Not covered

- Caddy in front of a server that checks `If-Match`: read in the source, not run.
- Traefik 3.8.3 was read, not run. Its compression code differs from 3.7.13 only in writer settings, flushing and hijacking, and its gzip library is 1.20.4 instead of 1.19.1; neither difference touches how `ETag` is handled.
- Content delivery networks and other proxies; WebDAV's `If` header and locks.
- How a native app's HTTP library or an MCP client handles these headers.
