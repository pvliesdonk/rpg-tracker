---
type: Reference
title: Resuming a server-sent event stream, and FastAPI's built-in support for it
description: How an event's id becomes the Last-Event-ID a browser sends when it reconnects, what a reload or a new EventSource keeps, how a server can tell a client to stop or start over, keep-alive comments, and what FastAPI 0.168's EventSourceResponse and ServerSentEvent provide.
subject_version: "WHATWG HTML Living Standard as of 18 December 2026; FastAPI 0.168.1 on Starlette 1.10.0"
valid_for: "HTML Living Standard (re-read on review); FastAPI 0.x"
generated:
  by: process:researching-references
  at: 2026-12-19T14:00:00+01:00
stale_after: 2027-06-19T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-19T14:30:00+01:00
status: stable
sources:
  - id: html-sse
    title: HTML Living Standard, §9.2 Server-sent events (last updated 18 December 2026)
    resource: https://html.spec.whatwg.org/multipage/server-sent-events.html
    accessed: 2026-12-19
  - id: fastapi-sse-docs
    title: FastAPI tutorial, "Server-Sent Events (SSE)"
    resource: https://fastapi.tiangolo.com/tutorial/server-sent-events/
    accessed: 2026-12-19
  - id: fastapi-release-notes
    title: FastAPI release notes (0.135.0 and later SSE fixes)
    resource: https://fastapi.tiangolo.com/release-notes/
    accessed: 2026-12-19
  - id: fastapi-sse-src
    title: FastAPI 0.168.1 source, fastapi/sse.py and fastapi/routing.py, as installed from uv.lock
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/sse.py
    accessed: 2026-12-19
  - id: mdn-eventsource
    title: MDN, EventSource (warning on the connection limit)
    resource: https://developer.mozilla.org/en-US/docs/Web/API/EventSource
    accessed: 2026-12-19
---

# Resuming a server-sent event stream, and FastAPI's built-in support for it

How a device that loses its live-update stream picks up where it left off:
which id the browser sends back, when it does not, and how a server can say
"start over" without ending the stream for good. It also records what FastAPI
ships for event streams, so the server does not hand-roll one. How an
`EventSource` reports a refused or redirected request is in
[what a browser app sees when its login ends](browser-login-failure-modes.md),
and is not repeated here.

## Scope

- Covers: the `id` and `retry` fields, the `Last-Event-ID` request header,
  what a reload keeps, partial events, the 204 and non-200 answers as a
  server's signals, keep-alive comments, the per-server connection limit, and
  FastAPI's `EventSourceResponse` and `ServerSentEvent`.
- Does not cover: authentication and failure reporting (the page above),
  what Traefik does to a long-lived connection (Live between devices measures
  it), WebSocket.
- Depended on by: no code yet. Informs research issue #13's verdict and the
  roadmap's Live between devices.

## Claims

### The last event ID

- Each `EventSource` object holds a "last event ID string", which "must
  initially be the empty string"; it is not exposed to script. [source:
  html-sse] (§9.2.2, the EventSource interface)
- So a page reload, or a new `EventSource`, starts with an empty last event
  ID and sends no `Last-Event-ID`: the ID lives on the object and the
  constructor sets none. The spec does not say this in one sentence; it
  follows from the two claims around it. [source: html-sse] (§9.2.2, §9.2.3)
- An `id` field sets the last event ID buffer to its value, unless the value
  contains U+0000 NULL, in which case the field is ignored. [source: html-sse]
  (§9.2.6, interpreting an event stream)
- The buffer becomes the object's last event ID when the event is
  dispatched, and stays until the server sets another; an event without an
  `id` field carries the last one seen. Nothing requires ids to be present or
  unique. [source: html-sse] (§9.2.6, dispatch)
- An `id` field with no value resets the last event ID to the empty string,
  so no `Last-Event-ID` is sent on the next reconnect. [source: html-sse]
  (§9.2.6, worked example)
- An event is dispatched only on a blank line; if the stream ends in the
  middle of an event, that event, and the id it carried, is discarded.
  [source: html-sse] (§9.2.6)
- On reestablishing the connection, the request carries `Last-Event-ID` set
  to the last event ID, UTF-8 encoded, if it is not empty; it is never sent on
  the first request. [source: html-sse] (§9.2.3, reestablish the connection;
  §9.2.4, the `Last-Event-ID` header)
- A script cannot set request headers on an `EventSource`, so a client that
  knows its position after a reload has to put it in the URL. [source:
  html-sse] (§9.2.2, `EventSourceInit` has only `withCredentials`)

### Reconnecting, stopping, starting over

- A `retry` field of ASCII digits sets the reconnection time in
  milliseconds; the browser waits that long, optionally longer (backoff),
  before reconnecting. [source: html-sse] (§9.2.6, §9.2.3)
- A normal end of the response body makes the browser reconnect; a network
  error other than an abort does too. [source: html-sse] (§9.2.2,
  processResponse)
- A status other than 200, or a `Content-Type` other than
  `text/event-stream`, fails the connection, and "once the user agent has
  failed the connection, it does not attempt to reconnect". [source: html-sse]
  (§9.2.3, fail the connection)
- "A client can be told to stop reconnecting using the HTTP 204 No Content
  response code." [source: html-sse] (§9.2.1, introduction, non-normative)
- So a server that finds a client's `Last-Event-ID` unusable cannot answer
  with a 4xx without ending live updates on that device for good; the only
  in-band way to say "start over" is a 200 stream whose first event says so.
  This is an inference from the two claims above.

### Proxies and connection limits

- "Legacy proxy servers are known to, in certain cases, drop HTTP connections
  after a short timeout. To protect against such proxy servers, authors can
  include a comment line (one starting with a ':' character) every 15 seconds
  or so." [source: html-sse] (§9.2.7, authoring notes)
- Clients that limit connections per server "might run into trouble when
  opening multiple pages from a site if each page has an EventSource to the
  same domain"; the spec names no number. [source: html-sse] (§9.2.7)
- MDN gives the HTTP/1.1 limit as six per browser and domain, and says
  HTTP/2 negotiates the number of streams (default 100). [unverified] Read
  once on MDN by a research agent and not re-found in the fetched page; MDN
  is a secondary source in any case, and the HTTP specifications would
  confirm both numbers.

### FastAPI's event streams

- FastAPI added event streams in 0.135.0 (1 March 2026): a path operation
  that `yield`s, with `response_class=EventSourceResponse`. [source:
  fastapi-sse-docs] [source: fastapi-release-notes]
- Yielding a `ServerSentEvent` sets `data` (always JSON-encoded), `event`,
  `id`, `retry` and `comment`; `raw_data` sends text unencoded. The model
  rejects an `id` containing NUL, CR or LF, matching the spec. [source:
  fastapi-sse-src] (`fastapi/sse.py`)
- The documented way to resume is to read `Last-Event-ID` as a header
  parameter, `last_event_id: Annotated[int | None, Header()] = None`, and skip
  what the client has; the docs say nothing about a history that is too old.
  [source: fastapi-sse-docs] (Resuming with Last-Event-ID)
- FastAPI sends a keep-alive comment (`: ping`) every 15 seconds without a
  message, and sets `Cache-Control: no-cache` and `X-Accel-Buffering: no`.
  [source: fastapi-sse-docs] (Technical Details) [source: fastapi-sse-src]
  (`_PING_INTERVAL = 15.0`)
- FastAPI 0.168.1 sends `id:` lines and passes a request's `Last-Event-ID`
  to a `Header()` parameter: a stream asked with `Last-Event-ID: 3` over
  events 1 to 5 returned events 4 and 5 with `id: 4` and `id: 5`, as
  `text/event-stream; charset=utf-8`. [observed: a 15-line app with
  `fastapi.testclient.TestClient` on 19 December 2026, Python 3.15.2; the
  script is in the working notes on issue #13]
- Client disconnects are not described in the docs. In the installed
  0.168.1 source, the generator runs in a producer task inside a task group
  entered on the request's exit stack, and that task group is cancelled once
  the streaming response completes, so the generator is cancelled rather than
  sent `GeneratorExit`. [source: fastapi-sse-src] (`fastapi/routing.py`,
  `_sse_producer_cm`)

## Where this project departs from the subject

Nothing is built yet.

## Not covered

- Traefik's timeouts on a long stream: Live between devices measures them.
- Whether Firefox and Safari keep to the reload behaviour above: the spec
  says so, and no run checked it.
