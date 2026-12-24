---
type: Reference
title: Starlette's authentication middleware
description: What Starlette's AuthenticationMiddleware does with a backend's answer, an anonymous request, an authentication error and each scope type, and how a request's headers and client address read.
subject_version: "Starlette 1.10.0"
valid_for: "Starlette 1.x"
generated:
  by: process:researching-references
  at: 2026-12-18T21:00:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T21:15:00+00:00
status: stable
sources:
  - id: st-auth-doc
    title: Starlette 1.10.0, docs/authentication.md
    resource: https://github.com/Kludex/starlette/blob/1.10.0/docs/authentication.md
    accessed: 2026-12-18
  - id: st-auth-mw
    title: Starlette 1.10.0 source, starlette/middleware/authentication.py
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/middleware/authentication.py
    accessed: 2026-12-18
  - id: st-auth-src
    title: Starlette 1.10.0 source, starlette/authentication.py
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/authentication.py
    accessed: 2026-12-18
  - id: st-requests-src
    title: Starlette 1.10.0 source, starlette/requests.py and starlette/datastructures.py (HTTPConnection.client, Headers.getlist)
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/datastructures.py
    accessed: 2026-12-18
  - id: fastapi-strict-content-type
    title: FastAPI 0.168.1 source, fastapi/applications.py, FastAPI(strict_content_type=...) docstring (read in .venv)
    resource: https://fastapi.tiangolo.com/advanced/strict-content-type/
    accessed: 2026-12-19
---

# Starlette's authentication middleware

How Starlette's `AuthenticationMiddleware` attaches a user to a request, as
the server's login uses it. Not covered: the `requires` decorator beyond a
note (the login refuses in a layer of its own, not per route), sessions.

## Scope

- Covers: `AuthenticationMiddleware`, `AuthenticationBackend`,
  `AuthCredentials`, `SimpleUser`, `UnauthenticatedUser`; header lookup and
  the client address on a connection.
- Does not cover: `requires` in depth, `SessionMiddleware`, OAuth.
- Also covers: whether Starlette or FastAPI ships a defence against forged requests.
- Depended on by: `src/whatshisname/api/login.py`, `scripts/developer_server.py`, `src/whatshisname/api/forgery.py`, `docs/design/login.md`.

## Claims

### What the middleware does

- It calls the backend's `authenticate(conn)` for `http` and `websocket`
  scopes only; any other scope (lifespan) passes through untouched.
  [source: st-auth-mw]
- A backend that returns `None` leaves the request anonymous:
  `scope["auth"]` becomes `AuthCredentials()` and `scope["user"]`
  `UnauthenticatedUser()`, and the request goes on to the application. The
  middleware refuses nothing by itself. [source: st-auth-mw]
  [pins: tests/api/test_oidc_login.py::test_the_api_without_a_login_session_is_refused_never_redirected]
- A backend that raises `AuthenticationError` gets the `on_error` answer
  instead; the default is a plain-text 400 with the error's text, and a
  WebSocket is closed with code 1000. [source: st-auth-mw]
  [source: st-auth-doc]
- A backend that returns a pair sets `scope["auth"]` and `scope["user"]`
  from it; `request.user` and `request.auth` read them. [source: st-auth-mw]
  [source: st-auth-doc]

### Users

- `SimpleUser(username)` is authenticated, and its `display_name` and
  `identity` are the username. `UnauthenticatedUser` is not authenticated
  and its `display_name` is `""`. [source: st-auth-src] [source: st-auth-doc]
- `requires("authenticated")` guards one endpoint; it is per route, so it
  cannot guard files a mount or `app.frontend()` serves.
  [source: st-auth-doc]

### Headers and the client address

- `conn.headers.getlist(name)` lowercases the name and returns every value
  of a header that occurs more than once, in order; header names arrive
  lowercased in ASGI, so the lookup is case-insensitive.
  [source: st-requests-src]
- A name spelled differently (`Remote_User` for `Remote-User`) is a
  different header to Starlette. [source: st-requests-src]
- `conn.client` is `None` when the scope has no client (a Unix socket),
  otherwise `(host, port)` from `scope["client"]`, which the server sets;
  see [uvicorn's proxy headers](uvicorn-proxy-headers.md) for what can
  change it. [source: st-requests-src] Nothing in the project reads the
  client address since the proxy login was removed (#283).

### Forged requests

- Starlette 1.10.0 ships middleware for authentication, body limits, CORS,
  errors, exceptions, gzip, an HTTPS redirect, OpenTelemetry, sessions,
  trusted hosts and WSGI, and none against forged requests; FastAPI 0.168.1
  re-exports CORS, gzip, the HTTPS redirect, trusted hosts and WSGI, and
  adds none. [observed: the files under `starlette/middleware/` and
  `fastapi/middleware/` in the project's environment, 2026-12-19]
- FastAPI's `strict_content_type` (default `True`) does not parse a body as
  JSON when the request has no `Content-Type`, against a forged request that
  skips the CORS preflight by leaving the header out. It covers JSON bodies
  only; a request without a body, such as a bare `POST`, is not affected.
  [source: fastapi-strict-content-type]
