---
type: Reference
title: A SvelteKit single-page build served by a Python server
description: What a SvelteKit single-page build contains, which requests its fallback page answers, how its files may be cached, where it can be served from, and what FastAPI and Starlette offer for serving it.
subject_version: "@sveltejs/kit 3.5.3, @sveltejs/adapter-static 4.0.1, FastAPI 0.168.1, Starlette 1.10.0; HTTP caching per RFC 9111 and RFC 8246"
valid_for: "SvelteKit 3.x with adapter-static 4.x, FastAPI 0.168.x, Starlette 1.x"
generated:
  by: process:researching-references
  at: 2026-12-16T17:10:00+00:00
stale_after: 2027-06-16T17:10:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-16T17:40:00+00:00
status: stable
sources:
  - id: kit-spa
    title: SvelteKit docs, Single-page apps
    resource: https://svelte.dev/docs/kit/single-page-apps
    accessed: 2026-12-16
  - id: adapter-static
    title: SvelteKit docs, Static site generation (adapter-static)
    resource: https://svelte.dev/docs/kit/adapter-static
    accessed: 2026-12-16
  - id: kit-config
    title: SvelteKit docs, Configuration (appDir, paths, version)
    resource: https://svelte.dev/docs/kit/configuration
    accessed: 2026-12-16
  - id: kit-preview-source
    title: SvelteKit 3.5.3 source, packages/kit/src/exports/vite/preview/index.js (read in client/node_modules)
    resource: https://github.com/sveltejs/kit/blob/%40sveltejs/kit%403.5.3/packages/kit/src/exports/vite/preview/index.js
    accessed: 2026-12-16
  - id: kit-version-source
    title: SvelteKit 3.5.3 source, packages/kit/src/runtime/app/state/client.svelte.js (read in client/node_modules)
    resource: https://github.com/sveltejs/kit/blob/%40sveltejs/kit%403.5.3/packages/kit/src/runtime/app/state/client.svelte.js
    accessed: 2026-12-16
  - id: fastapi-frontend
    title: FastAPI docs, Frontend
    resource: https://fastapi.tiangolo.com/tutorial/frontend/
    accessed: 2026-12-16
  - id: fastapi-frontend-source
    title: FastAPI 0.168.1 source, fastapi/routing.py (_FrontendStaticFiles, _FrontendRoute; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/routing.py
    accessed: 2026-12-16
  - id: starlette-staticfiles
    title: Starlette docs, Static Files
    resource: https://starlette.dev/staticfiles/
    accessed: 2026-12-16
  - id: starlette-staticfiles-source
    title: Starlette 1.10.0 source, starlette/staticfiles.py (read in .venv)
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/staticfiles.py
    accessed: 2026-12-16
  - id: rfc9111
    title: RFC 9111, HTTP Caching
    resource: https://www.rfc-editor.org/rfc/rfc9111.html
    accessed: 2026-12-16
  - id: rfc8246
    title: RFC 8246, HTTP Immutable Responses
    resource: https://www.rfc-editor.org/rfc/rfc8246.html
    accessed: 2026-12-16
---

# A SvelteKit single-page build served by a Python server

This page records what the client's build is, which requests its fallback page must answer, how each of its files may be cached, and what FastAPI and Starlette provide for serving it. It covers serving the build from the same origin as the API, at the root path. It leaves out server-side rendering, prerendering and serving from a storage bucket, none of which the client uses. `src/rpg_tracker/api/client_files.py` depends on it, and so does the Server section of `docs/design/architecture.md`.

## Scope

- Covers: the shape of an adapter-static build in single-page mode, the fallback page, cache lifetimes for its files, base paths, and FastAPI's `app.frontend()` and Starlette's `StaticFiles` as ways to serve it.
- Does not cover: compression, a reverse proxy's own caching, service workers, and how the image copies the build (#20).
- Depended on by: `src/rpg_tracker/api/client_files.py` (`ClientFiles`, `cache_control`, `accepts_html`), `src/rpg_tracker/api/app.py` (`RPG_TRACKER_CLIENT_DIR`), `docs/design/architecture.md` § Server.

## Claims

### The build and its fallback page

- In single-page mode, the fallback page is an HTML page SvelteKit makes from the page template. It loads the app and sends it to the route in the address, and the server answers it for any address it cannot serve otherwise. [source: kit-spa] (Usage)
- The page's name depends on the host: `200.html` is common, and SvelteKit advises against `index.html` because that name collides with a prerendered home page. [source: kit-spa] (Usage) [source: adapter-static] (Options > fallback)
- With `ssr = false` and no prerendered page, the build holds only the fallback page, the hashed files under `_app/immutable/`, `_app/version.json`, and the contents of `client/static/` (`robots.txt`). There is no `index.html`, so a server that looks for one finds nothing at `/`. [observed: `make build-client` at e0c858d, then `find client/build -type f`]
- The docs give no status code for the fallback page. Surge, which the docs cite, answers `200.html` for every request that matches no file. [source: kit-spa] (Usage) Answering 200 to a navigation is this project's choice, since the client's router, not the server, decides that an address is unknown. [pins: tests/api/test_client_files.py::test_a_navigation_outside_the_build_gets_the_fallback_page]

### Caching

- SvelteKit's own preview server marks only `/_app/immutable/` as `public,max-age=31536000,immutable`, with the comment "only apply to immutable directory, not e.g. version.json". [source: kit-preview-source] (the `sirv` `setHeaders` callback)
- The file names under `_app/immutable/` carry a hash of their content, so a new build names its files differently. [observed: `make build-client` at e0c858d, then again after changing the text of `app_title` in `client/messages/en.json`; the message's chunk, `entry/app`, and nodes `0` and `2` got new names, and the other files kept theirs]
- The client fetches `_app/version.json` with a request header `cache-control: no-cache`, to find out whether a newer build is deployed. [source: kit-version-source] (`check()`) It also checks when a tab regains focus. Polling is set by `version.pollInterval`, whose default is one hour. [source: kit-config] (version)
- A response without explicit freshness that has `Last-Modified` may be reused by a cache for a heuristic time, typically a tenth of the time since its last modification. A fallback page sent without `Cache-Control` can therefore outlive a deployment on a phone, and then ask for hashed files the new build no longer holds. [source: rfc9111] (4.2.2)
- `no-cache` forbids reusing a stored response without first validating it with the origin; it does not forbid storing it. [source: rfc9111] (5.2.2.4) Starlette's `FileResponse` sends `ETag` and `Last-Modified`, and `StaticFiles` answers 304 to a matching `If-None-Match` or `If-Modified-Since`, so revalidation costs a round trip, not the file. [source: starlette-staticfiles-source] (`is_not_modified` and `file_response`)
- `immutable` says the origin will not change the response during its freshness lifetime, so a client should not send a conditional request for it while it is fresh, even on reload, unless the user forces one. It adds no lifetime of its own: once stale, the response is revalidated as usual, so it goes with a long `max-age`. [source: rfc8246] (section 2) Clients should ignore it outside an authenticated context such as HTTPS. [source: rfc8246] (section 3)
- This project sends `public, max-age=31536000, immutable` for `_app/immutable/` and `no-cache` for every other file of the build, the fallback page included. [pins: tests/api/test_client_files.py::test_only_hashed_assets_are_cached_forever, tests/api/test_client_files.py::test_a_hashed_asset_is_served_and_cached_forever] [observed: `curl -D -` against `uvicorn` with `RPG_TRACKER_CLIENT_DIR=client/build`]

### Base path

- `paths.base` must start, but not end, with `/`, or be empty. It is the path the app is served from, and links must carry it. [source: kit-config] (paths)
- The fallback page always uses absolute asset paths, whatever `paths.relative` says. [source: kit-spa] (Usage) [source: kit-config] (paths) The built `200.html` links `/_app/immutable/...`. [observed: `client/build/200.html` at e0c858d] So the build as configured works only at the root of its origin. Serving it under a sub-path would need `paths.base` set at build time, not only a server prefix.

### Which requests should get the page

- A missing script or stylesheet should answer 404, not the page: given HTML, a browser cannot run the module, and the old page cannot recover. FastAPI's frontend fallback is therefore sent only to GET or HEAD requests whose `Accept` names `text/html` or `application/xhtml+xml`. [source: fastapi-frontend] (Client-Side Routing) This project uses the same rule, and treats a quality of zero as refusal. [pins: tests/api/test_client_files.py::test_html_named_with_a_quality_above_zero_is_a_page_request, tests/api/test_client_files.py::test_html_refused_or_not_named_is_not_a_page_request, tests/api/test_client_files.py::test_a_missing_asset_is_a_404_not_the_page]
- Chromium sends `Accept: text/html,application/xhtml+xml,...` for a navigation and `*/*` for a module script and for the client's `fetch()` of `/api/version`. [observed: Playwright's `request.allHeaders()` on a load of `/` in Chromium against `uvicorn` with `RPG_TRACKER_CLIENT_DIR=client/build`]
- Through the server alone, a deep link and `/` load the page and its scripts with no page error, and the page reads `/api/version` from the same origin. [observed: the same setup, loading `/some/deep/link` and `/`; the page showed the server's name and version]

### FastAPI's `app.frontend()`

- `app.frontend(path, directory=..., fallback=...)` serves a static build as low-priority routes. Path operations are matched first. [source: fastapi-frontend] (Frontend)
- `fallback` accepts only `"auto"`, `"index.html"`, `"404.html"` or `None`. `"index.html"` is sent with status 200 to navigation requests, and `"404.html"` with status 404. `"auto"` picks `404.html` if present, otherwise `index.html`. [source: fastapi-frontend] (Client-Side Routing, Custom 404 Page, Fallback Auto) [source: fastapi-frontend-source] (`_FrontendRoute.__init__` and `_FrontendStaticFiles.get_response`)
- With a build whose fallback is `200.html`, `app.frontend("/", ...)` answers 404 even at `/`. [observed: a spike calling `app.frontend` on `create_app()`, with a directory holding `200.html` and one chunk, run through Starlette's TestClient at e0c858d]
- With the fallback renamed `index.html`, a navigation to an unknown `/api/...` path gets the page with status 200, because the frontend route matches every path no path operation matched. [observed: the same spike]
- The docs mention neither `Cache-Control` nor caching, and the spike's responses carried none. [source: fastapi-frontend] [observed: the same spike]
- `check_dir="auto"` raises when the directory is missing, unless `FASTAPI_ENV=development`, in which case it only warns. [source: fastapi-frontend] (Check Directory)

### Starlette's `StaticFiles`

- The signature is `StaticFiles(directory=None, packages=None, html=False, check_dir=True, follow_symlink=False)`. `check_dir` makes sure the directory exists on instantiation. [source: starlette-staticfiles] On a missing directory it raises `RuntimeError` ("Directory '...' does not exist"). [source: starlette-staticfiles-source] (`__init__`) [pins: tests/api/test_client_files.py::test_a_missing_build_stops_the_server_from_starting]
- With `html=True`, it serves `index.html` for a directory and `404.html` with status 404 for a missing file. It has no option for any other fallback name. [source: starlette-staticfiles] [source: starlette-staticfiles-source] (`get_response`)
- It answers 405 to a method other than GET or HEAD, and keeps every resolved path inside the directory (a `commonpath` check, after `realpath` only when `follow_symlink` is on). [source: starlette-staticfiles-source] (`get_response` and `lookup_path`) [pins: tests/api/test_client_files.py::test_a_write_outside_the_api_is_refused]

## Where this project departs from the subject

- The client is served by a `StaticFiles` subclass of its own (`ClientFiles`), not by `app.frontend()`, which the installed FastAPI skill recommends. As observed above, `app.frontend()` cannot name `200.html`, and SvelteKit advises against renaming it `index.html`. It would send the page to a navigation under `/api`, and it sets no `Cache-Control`. Each gap would need a workaround of its own.
- `ClientFiles` is the router's default application, not a route or a mount, so it sees only requests that matched no route at all. A wrong method on an API route still gets the router's 405, and any path under `/api` goes to the router's own 404. [pins: tests/api/test_client_files.py::test_a_wrong_method_on_an_api_route_is_still_a_405, tests/api/test_client_files.py::test_an_unknown_api_path_is_a_json_404_even_for_a_navigation]
- A build without its fallback page stops the server from starting, rather than answering 404 to every navigation. [pins: tests/api/test_client_files.py::test_a_build_without_its_fallback_page_stops_the_server_from_starting]

## Not covered

- How the owner's proxy and its login layer treat these headers: whether the proxy caches, strips `immutable`, or answers a navigation with a login redirect. Milestone 2 (Running at home) settles it with the first deployment.
- Whether a phone's home-screen web app honours `no-cache` on the fallback page as a browser tab does. Also settled by milestone 2's deployment.
- Compression of the build's files. Nothing compresses them today; a proxy may.
