---
type: Reference
title: How published APIs list changes from a resume token
description: How Google Drive, Google Calendar, Microsoft Graph, CouchDB and Kubernetes list changes since a token, what one change carries, and what each answers when the token is too old or not its own.
subject_version: "Pages as published on 22 December 2026 (Drive API v3, Calendar API v3, Microsoft Graph v1.0, CouchDB 3.5, Kubernetes documentation at 8aa6b01)"
valid_for: "Pages as of December 2026 (re-read on review)"
generated:
  by: process:researching-references
  at: 2026-12-22T21:16:04+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T21:40:00+01:00
status: stable
sources:
  - id: drive-change
    title: "Google Drive API v3 reference, REST Resource: changes"
    resource: https://developers.google.com/workspace/drive/api/reference/rest/v3/changes
    accessed: 2026-12-22
  - id: drive-list
    title: "Google Drive API v3 reference, changes.list"
    resource: https://developers.google.com/workspace/drive/api/reference/rest/v3/changes/list
    accessed: 2026-12-22
  - id: drive-guide
    title: "Google Drive API guide, Retrieve changes"
    resource: https://developers.google.com/workspace/drive/api/guides/manage-changes
    accessed: 2026-12-22
  - id: calendar-sync
    title: "Google Calendar API guide, Synchronize resources efficiently"
    resource: https://developers.google.com/workspace/calendar/api/guides/sync
    accessed: 2026-12-22
  - id: graph-delta
    title: "Microsoft Graph docs, Use delta query to track changes, at commit bb9ba2f"
    resource: https://github.com/microsoftgraph/microsoft-graph-docs-contrib/blob/bb9ba2fd2eb76d168b667f522aeda0d3c22fadc1/concepts/delta-query-overview.md
    accessed: 2026-12-22
  - id: couch-changes
    title: "Apache CouchDB 3.5 documentation, /{db}/_changes"
    resource: https://docs.couchdb.org/en/stable/api/database/changes.html
    accessed: 2026-12-22
  - id: couch-repl
    title: "Apache CouchDB 3.5 documentation, CouchDB Replication Protocol"
    resource: https://docs.couchdb.org/en/stable/replication/protocol.html
    accessed: 2026-12-22
  - id: k8s-concepts
    title: "Kubernetes documentation, Kubernetes API Concepts, at commit 8aa6b01"
    resource: https://github.com/kubernetes/website/blob/8aa6b01d098d4d6d187215bce708985d06186845/content/en/docs/reference/using-api/api-concepts.md
    accessed: 2026-12-22
  - id: k8s-watch-src
    title: "Kubernetes apimachinery source, pkg/watch/watch.go, at commit 2f186e6"
    resource: https://github.com/kubernetes/apimachinery/blob/2f186e6d462f9b4b61dd7c279d7413762d3988ba/pkg/watch/watch.go
    accessed: 2026-12-22
  - id: stripe-v2
    title: "Stripe docs, API v2 overview"
    resource: https://docs.stripe.com/api-v2-overview
    accessed: 2026-12-22
  - id: rfc9110
    title: "RFC 9110, HTTP Semantics, §15.5.11 (410 Gone)"
    resource: https://www.rfc-editor.org/rfc/rfc9110
    accessed: 2026-12-22
---

# How published APIs list changes from a resume token

How five public APIs let a client ask "what changed since I last looked?": Google Drive, Google Calendar, Microsoft Graph, CouchDB and Kubernetes. For each: where the token comes from, what one change carries, and what is answered when the token is too old or belongs to something else. It recommends nothing. Replicache's and Electric's versions of the same idea are in [change history and live update patterns](change-history-and-live-update-patterns.md); how a browser resumes an event stream is in [server-sent events](server-sent-events-resume.md).

## Scope

- Covers: the token, one change's content, order and repeats, and an unusable token, as each API documents them.
- Does not cover: webhook delivery, how each service stores its changes, conflict resolution.
- Depended on by: the API design of research issue #391. Nothing is built yet.
- Everything here was read, not run: no request was sent to any of these services.
- "Change" is the sources' word here, not the [ontology](../ontology.md)'s term.

## Claims

### Side by side

| API | One change carries | Token too old |
| --- | --- | --- |
| Drive `changes.list` | id, time, and the file's state now | tokens do not expire |
| Calendar `syncToken` | the resource as it is now; deleted ones included | 410, wipe and sync again |
| Graph `delta` | id and at least the changed properties; removed: id and a reason | 40X error; 410 for a reset |
| CouchDB `_changes` | id and revision; the document on request | not documented |
| Kubernetes watch | type and the new state; deleted: the last state | 410, list again |

None of the pages read describes a change that carries both the state before and the state after. The claims below give the evidence for each row.

### Google Drive

- A client gets its first token from `changes.getStartPageToken`, then passes it to `changes.list`. While pages remain the answer has `nextPageToken`; the last page has `newStartPageToken`, to be stored for next time. [source: drive-guide]
- Changes come oldest first. [source: drive-guide]
- A change has `fileId`, `time`, `changeType`, `removed` and `file`: "The updated state of the file", present unless the file was removed from the list. [source: drive-change]
- `removed` covers deletion and "loss of access" alike. [source: drive-change]
- "The page token doesn't expire." [source: drive-list]
- What an invalid token gets: [unverified] the pages read do not say; a request with a made-up token would settle it.
- A push notification does not "contain details about the changes"; it says that there are some, and the client then reads the list. [source: drive-guide]

### Google Calendar

- A list request with `syncToken` returns what was modified since, and "the result will always contain deleted entries" so that clients can remove them. [source: calendar-sync]
- A sync token can be invalidated "for various reasons including token expiration or changes in related ACLs". The server then answers 410, which "should trigger a full wipe of the client’s store and a new full sync". [source: calendar-sync]
- The query parameters should be the same on every request of a sequence, the first included; disallowed restrictions get 400. [source: calendar-sync]

### Microsoft Graph delta queries

- The first call to a collection's `delta` function returns its current contents, page by page through `@odata.nextLink`, and ends with an `@odata.deltaLink`. Following that link later gives the changes since. The tokens are opaque and encode the query's own parameters. [source: graph-delta]
- For some resources `$deltatoken=latest` gives a link from now on, with no data. [source: graph-delta]
- A new item has its standard representation; an updated one has its id "with *at least* the updated properties". [source: graph-delta]
- A removed item has its id and an `@removed` object, whose reason is `changed` (it can be restored) or `deleted` (it cannot). A restored item appears as newly created. [source: graph-delta]
- Order is not to be relied on, an item may appear more than once, and the application "must be prepared for replays". [source: graph-delta]
- A reset answers `410 Gone` with a `Location` header holding a URL with an empty token; the client starts with a full synchronization. It usually follows maintenance or a migration of the tenant. [source: graph-delta]
- An expired token gets "a 40X-series error with error codes such as `syncStateNotFound`". Tokens for directory objects last seven days; for Outlook items the limit depends on a cache. [source: graph-delta]

### CouchDB

- `since` takes an update sequence, or `now`; each row has `seq`, `id`, `changes` (revision ids) and `deleted` if so. `include_docs=true` adds the document. [source: couch-changes]
- "Only the most recent change for a given document is guaranteed to be provided". [source: couch-changes]
- One feed has four modes: normal, longpoll, continuous and eventsource. A `Last-Event-ID` header overrides `since`. [source: couch-changes]
- Results are "partially ordered" and may repeat, so a reader should be idempotent. [source: couch-changes]
- The listed status codes are 200, 400, 401 and 403; none is for an old sequence. What an unknown or foreign sequence gets: [unverified] a request to a running CouchDB would settle it. [source: couch-changes]
- The replicator does not trust a sequence alone: it compares `session_id` values in logs kept on both sides, takes the latest common one as its checkpoint, and with "no common ancestry" must run a full replication. [source: couch-repl]

### Kubernetes watch

- A list answer carries a `resourceVersion`; a watch from that version streams every later change, so none is missed between the two. [source: k8s-concepts]
- An event has a type and an object: for `ADDED` and `MODIFIED` the new state, for `DELETED` "the state of the object immediately before deletion". [source: k8s-watch-src]
- History is kept for a limited time, five minutes by default with etcd 3. When the version is gone the client must recognise `410 Gone`, clear its cache, list again and watch from the new version. [source: k8s-concepts]
- A `BOOKMARK` event carries only a `resourceVersion`, so that a quiet client's position stays recent. [source: k8s-concepts]
- A version the server does not recognise is a separate case. A get or list may wait and then answer 504, or send `Retry-After`, with the message "Too large resource version"; a watch may wait until the request times out. [source: k8s-concepts]
- Paging has the same limit: a `continue` token expires, by default after five minutes, and then gets 410. [source: k8s-concepts]

### The status code, and full or thin changes

- 410 means that the target is gone and that this "is likely to be permanent". A 410 is cacheable by default unless the response says otherwise. [source: rfc9110] (§15.5.11)
- Calendar, Graph and Kubernetes answer 410 to a request that polls or opens a watch. On a browser's `EventSource` any status but 200 ends the connection for good: [server-sent events](server-sent-events-resume.md).
- Stripe moved the other way from a full state: most v1 events hold a snapshot of the object, v2 events are "thin events", and the v1 thin form is described as "a minimal, unversioned push payload". [source: stripe-v2]

## Where this project departs from the subject

Nothing is built yet.

## Not covered

- A database restored from a backup, where old tokens name changes that no longer exist: only CouchDB's log comparison and the Graph reset come near it.
- Microsoft's guideline on change tracking (`graph/patterns/change-tracking.md`): a secret scanner blocked reading it.
