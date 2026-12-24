---
type: Reference
title: Serving an ASGI application under a path prefix a proxy strips
description: What the ASGI root_path is, how uvicorn's root_path setting fills it, how Starlette and FastAPI route, serve files and document the API with it, and what middleware must do to read the path the way routing does.
subject_version: "ASGI 3.0 (HTTP spec 2.5), uvicorn 0.57.0, Starlette 1.10.0, FastAPI 0.168.1"
valid_for: "uvicorn 0.x, Starlette 1.x, FastAPI 0.x"
generated:
  by: process:researching-references
  at: 2026-12-18T19:40:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T19:55:00+00:00
status: stable
sources:
  - id: asgi-www
    title: ASGI specification, "HTTP & WebSocket ASGI Message Format" (HTTP connection scope, WSGI compatibility)
    resource: https://github.com/django/asgiref/blob/main/specs/www.rst
    accessed: 2026-12-18
  - id: uv-settings
    title: uvicorn Docs, "Settings" (section HTTP, --root-path)
    resource: https://github.com/Kludex/uvicorn/blob/main/docs/settings.md
    accessed: 2026-12-18
  - id: uv-notes
    title: uvicorn release notes, 0.26.0 (January 16, 2024)
    resource: https://github.com/Kludex/uvicorn/blob/main/docs/release-notes.md
    accessed: 2026-12-18
  - id: uv-pr-2213
    title: uvicorn pull request 2213, "Update root_path handling ... to include the root path prefix in the full ASGI path as per the ASGI spec"
    resource: https://github.com/Kludex/uvicorn/pull/2213
    accessed: 2026-12-18
  - id: uv-h11-src
    title: uvicorn 0.57.0 source, uvicorn/protocols/http/h11_impl.py and httptools_impl.py
    resource: https://github.com/Kludex/uvicorn/blob/0.57.0/uvicorn/protocols/http/h11_impl.py
    accessed: 2026-12-18
  - id: st-utils-src
    title: Starlette 1.10.0 source, starlette/_utils.py (get_route_path), routing.py, staticfiles.py
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/_utils.py
    accessed: 2026-12-18
  - id: st-notes
    title: Starlette release notes (0.35.0, 0.38.4, 0.39.1, 1.10.0)
    resource: https://github.com/Kludex/starlette/blob/1.10.0/docs/release-notes.md
    accessed: 2026-12-18
  - id: st-issue-2599
    title: Starlette issue 2599, "0.35.0 refactor of root_path handling is potentially returning incorrect route"
    resource: https://github.com/Kludex/starlette/issues/2599
    accessed: 2026-12-18
  - id: fa-behind-a-proxy
    title: FastAPI 0.168.1 docs, "Behind a Proxy" (Proxy with a stripped path prefix, Additional servers)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/docs/en/docs/advanced/behind-a-proxy.md
    accessed: 2026-12-18
  - id: fa-src
    title: FastAPI 0.168.1 source, fastapi/applications.py (setup, openapi, docs) and fastapi/routing.py (frontend)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/applications.py
    accessed: 2026-12-18
  - id: httpx-asgi-src
    title: httpx2 source, httpx2/_transports/asgi.py (ASGITransport)
    resource: https://pypi.org/project/httpx2/
    accessed: 2026-12-18
---

# Serving an ASGI application under a path prefix a proxy strips

The owner's Traefik serves the notebook at `/tracker` and strips that prefix
before passing a request on (`traefik-forward-auth.md`). This page records
how the ASGI stack the server runs on is told about such a prefix, and what
each layer then does with it. Not covered: proxies that keep the prefix,
mounted sub-applications beyond a note, Gunicorn and other servers.

## Scope

- Covers: the scope keys `root_path` and `path`; uvicorn's `root_path`
  setting; how Starlette routing, `StaticFiles` and FastAPI's `frontend()`
  match a path; FastAPI's docs page and OpenAPI `servers` under a root
  path; how pure ASGI middleware reads the path; the test transport.
- Depended on by: `src/whatshisname/api/serve.py`, `login.py`,
  `client_files.py`, `forgery.py`, `problems.py`;
  `docs/design/architecture.md` § Server and § Image.

## Claims

### The specification

- `root_path` is "the root path this application is mounted at; same as
  `SCRIPT_NAME` in WSGI", optional, empty when missing. [source: asgi-www] (HTTP connection scope)
- `path` includes the root path: the WSGI mapping derives `PATH_INFO` "by
  stripping `root_path` from `path`". [source: asgi-www] (WSGI compatibility)

### uvicorn

- `--root-path` (`root_path` in `uvicorn.run` and `Config`) sets "the ASGI
  `root_path` for applications submounted below a given URL path"; default
  empty. [source: uv-settings] The `whatshisname` command passes it from
  `WHATSHISNAME_ROOT_PATH`. [pins: tests/api/test_serve.py::test_the_command_passes_the_root_path_to_uvicorn]
- Since 0.26.0 uvicorn puts the root path in front of the request target in
  both `path` and `raw_path`, to follow the specification; before, `path`
  was left without it. [source: uv-notes] [source: uv-pr-2213] uvicorn 0.57.0 does it unconditionally
  (`full_path = self.root_path + path`) in the h11 and httptools protocols
  and for WebSockets, whether or not the request came through the proxy. [source: uv-h11-src]
- So a request a client sends straight to the server, such as the image's
  health check at `/api/health`, still reaches the route: uvicorn makes it
  `/tracker/api/health`, and routing takes `/tracker` off again. A request
  that arrives with the prefix still on becomes `/tracker/tracker/...` and
  matches nothing. [observed: `uvicorn.run(create_app(...), root_path="/tracker")`, curl to 127.0.0.1, 18 December 2026: `/api/version` with a name 200, `/tracker/api/health` 404]
- uvicorn neither checks nor normalises the value: it is concatenated as
  given, so a trailing slash yields `//` in every path. [source: uv-h11-src] The command
  therefore refuses a value without a leading slash or with a trailing one. [pins: tests/api/test_serve.py::test_the_command_does_not_start_with_a_root_path_uvicorn_would_mangle]

### Starlette

- Routing, `Mount` and `StaticFiles` match on `get_route_path(scope)`, which
  removes `root_path` from the front of `path` only at a segment boundary
  (`/product` is not taken off `/products`). [source: st-utils-src] That boundary was a bug
  fixed in 0.38.4. [source: st-issue-2599] [source: st-notes]
- `get_route_path` lives in the private module `starlette._utils`; Starlette
  offers no public equivalent and its middleware documentation says nothing
  about `root_path`. [source: st-utils-src] FastAPI imports it from there for its own routing
  and for `frontend()`. [source: fa-src]
- A pure ASGI middleware sees the scope before routing, with `path` still
  prefixed; one that compares `scope["path"]` with an unprefixed path
  disagrees with routing whenever a root path is set. [observed: same run as above, before the fix: `/api/health` without a name 401, refusals under /api `text/plain`]
  The login and `ClientCacheControl` therefore read the path through
  `get_route_path`, so they match exactly what routing matches. [observed: `RPG_TRACKER_ROOT_PATH=/tracker rpg-tracker`, curl to 127.0.0.1, 18 December 2026: `/api/health` without a name 200, `/api/version` without one 401 `application/json`, since #441 `application/problem+json`] [pins: tests/api/test_login.py::test_under_a_root_path_an_open_path_is_still_open_and_a_refusal_still_a_problem, tests/api/test_client_files.py::test_under_a_root_path_the_api_is_still_told_apart_from_the_build]

### FastAPI

- FastAPI's documented way to serve behind a proxy that strips a prefix is
  the server's `--root-path`; `FastAPI(root_path=...)` is deprecated since
  0.145.0 because it was not consistent with the server's setting. [source: fa-behind-a-proxy]
- The docs page at `docs_url` asks for the description at
  `root_path + openapi_url`. [source: fa-src] (`setup`) [pins: tests/api/test_docs_page.py::test_under_a_root_path_the_docs_and_the_description_name_the_prefix]
- The OpenAPI document gets `servers: [{"url": root_path}]` in front of any
  servers given, unless `root_path_in_servers=False`; with no root path the
  key is left out, which means `/`. [source: fa-behind-a-proxy] [source: fa-src] [observed: same run, `servers` was `[{'url': '/tracker'}]`]

### Tests

- httpx2's `ASGITransport(app, root_path=...)` puts the given `root_path` in
  the scope and the request's path in `path` unchanged; to reproduce
  uvicorn, request the prefixed path. [source: httpx-asgi-src]
