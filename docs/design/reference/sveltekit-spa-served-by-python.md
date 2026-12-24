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
  - id: kit-router-types
    title: SvelteKit 3.5.3, types/index.d.ts, KitConfig router.type and paths.relative (read in client/node_modules)
    resource: https://github.com/sveltejs/kit/blob/%40sveltejs/kit%403.5.3/packages/kit/types/index.d.ts
    accessed: 2026-12-18
  - id: kit-render-source
    title: SvelteKit 3.5.3 source, packages/kit/src/runtime/server/page/render.js (read in client/node_modules)
    resource: https://github.com/sveltejs/kit/blob/%40sveltejs/kit%403.5.3/packages/kit/src/runtime/server/page/render.js
    accessed: 2026-12-18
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
  - id: rfc9110
    title: RFC 9110, HTTP Semantics
    resource: https://www.rfc-editor.org/rfc/rfc9110.html
    accessed: 2026-12-17
  - id: rfc8246
    title: RFC 8246, HTTP Immutable Responses
    resource: https://www.rfc-editor.org/rfc/rfc8246.html
    accessed: 2026-12-16
---

# A SvelteKit single-page build served by a Python server

This page records what the client's build is, which requests its fallback page must answer, how each of its files may be cached, and what FastAPI and Starlette provide for serving it. It covers serving the build from the same origin as the API, at the root path or under a path prefix that a proxy strips. It leaves out server-side rendering, prerendering and serving from a storage bucket, none of which the client uses. `src/rpg_tracker/api/app.py` and `src/rpg_tracker/api/client_files.py` depend on it, and so does the Server section of `docs/design/architecture.md`.

## Scope

- Covers: the shape of an adapter-static build in single-page mode, the fallback page and its name, cache lifetimes for its files, base paths, and FastAPI's `app.frontend()`, which serves the build here.
- Does not cover: compression, a reverse proxy's own caching, service workers, and how the image copies the build (#20).
- Depended on by: `src/whatshisname/api/app.py` (`WHATSHISNAME_CLIENT_DIR`, the setting), `src/whatshisname/api/client_files.py` (`client_router`, which calls `frontend()`, `ClientCacheControl`, `cache_control`), `client/vite.config.ts` (the adapter's `fallback`), `docs/design/architecture.md` § Server.

## Claims

### The build and its fallback page

- In single-page mode, the fallback page is an HTML page SvelteKit makes from the page template. It loads the app and sends it to the route in the address, and the server answers it for any address it cannot serve otherwise. [source: kit-spa] (Usage)
- The page's name depends on the host. `200.html` is common, and SvelteKit advises against `index.html` "as it may conflict with prerendering": a prerendered home page would be written to the same file. [source: kit-spa] (Usage) [source: adapter-static] (Options > fallback)
- With no prerendered page (`ssr = false` until #262, hash routing since), the build holds only the fallback page, the hashed files under `_app/immutable/`, `_app/version.json`, and the contents of `client/static/` (`robots.txt`). [observed: `make build-client` at e0c858d with the fallback named `200.html`, and at 1367ba1 with it named `index.html`, then `ls client/build`]
- The docs give no status code for the fallback page. Surge, which the docs cite, answers `200.html` for every request that matches no static asset or prerendered page. [source: kit-spa] (Usage) This project answers it with status 200, since the client's router, not the server, decides that an address is unknown. Since #262 the route is in the address's hash, so a deep path reaches the server only when typed or linked without one. [pins: tests/api/test_client_files.py::test_a_deep_link_gets_the_fallback_page_to_revalidate]

### Caching

- SvelteKit's own preview server marks only `/_app/immutable/` as `public,max-age=31536000,immutable`, with the comment "only apply to immutable directory, not e.g. version.json". [source: kit-preview-source] (the `sirv` `setHeaders` callback)
- The file names under `_app/immutable/` carry a hash of their content, so a new build names its files differently. [observed: `make build-client` at e0c858d, then again after changing the text of `app_title` in `client/messages/en.json`; the message's chunk, `entry/app`, and nodes `0` and `2` got new names, and the other files kept theirs]
- The client fetches `_app/version.json` with a request header `cache-control: no-cache`, to find out whether a newer build is deployed. [source: kit-version-source] (`check()`) It also checks when a tab regains focus. Polling is set by `version.pollInterval`, whose default is one hour. [source: kit-config] (version)
- A response without explicit freshness that has `Last-Modified` may be reused by a cache for a heuristic time, typically a tenth of the time since its last modification. A fallback page sent without `Cache-Control` can therefore outlive a deployment on a phone, and then ask for hashed files the new build no longer holds. [source: rfc9111] (4.2.2)
- `no-cache` forbids reusing a stored response without first validating it with the origin; it does not forbid storing it. [source: rfc9111] (5.2.2.4) Starlette's `FileResponse` sends `ETag` and `Last-Modified`, and `StaticFiles` answers 304 to a matching `If-None-Match` or `If-Modified-Since`, so revalidation costs a round trip, not the file. [source: starlette-staticfiles-source] (`is_not_modified` and `file_response`) FastAPI's frontend serves files through the same `StaticFiles` code. [source: fastapi-frontend-source] (`_FrontendStaticFiles`, a `StaticFiles` subclass) [observed: `curl` with `If-None-Match` set to a chunk's `ETag`, against `uvicorn` with `RPG_TRACKER_CLIENT_DIR=client/build` at 1367ba1, answered 304 with the chunk's `Cache-Control`; at 1454e26 with this page's later rule, it answered 304 with `no-cache`]
- `immutable` says the origin will not change the response during its freshness lifetime, so a client should not send a conditional request for it while it is fresh, even on reload, unless the user forces one. It adds no lifetime of its own: once stale, the response is revalidated as usual, so it goes with a long `max-age`. [source: rfc8246] (section 2) Clients should ignore it outside an authenticated context such as HTTPS. [source: rfc8246] (section 3)
- `app.frontend()` answers a navigation to a missing path with the fallback page, also under `_app/immutable/`. A cache rule read from the path alone would keep that page for a year under the name of a chunk a later build may use. [observed: `curl -H 'Accept: text/html'` for `/_app/immutable/chunks/future.js` against `uvicorn` with `RPG_TRACKER_CLIENT_DIR=client/build` answered the page with `immutable`, before this was fixed]
- A server sending a 304 must send any `Cache-Control` it would have sent in a 200 to the same request. [source: rfc9110] (15.4.5) A cache that gets a 304 replaces the stored response's fields with those the 304 carries. [source: rfc9111] (3.2, 4.3.4) A 304 from `StaticFiles` carries no `Content-Type`. [source: starlette-staticfiles-source] (`NotModifiedResponse`'s copied headers)
- This project decides each 200 of the build from the answer, not the request: `public, max-age=31536000, immutable` under `_app/immutable/` when the answer names a type other than `text/html`, and `no-cache` for every other 200, the fallback page and an answer without a type included. Every 304 gets `no-cache`, since it has no type to tell the page from a chunk; for a chunk that departs from the 200's value, which RFC 9110 asks the 304 to repeat. An error or anything under `/api` gets no such header from it. A browser with `immutable` rarely sends a conditional request for a chunk, so the 304 rule costs little. [pins: tests/api/test_client_files.py::test_only_hashed_files_are_cached_forever, tests/api/test_client_files.py::test_a_file_of_the_build_gets_its_cache_control, tests/api/test_client_files.py::test_the_answers_type_decides_not_the_requests_accept, tests/api/test_client_files.py::test_a_not_modified_answer_is_revalidated, tests/api/test_client_files.py::test_an_error_outside_the_api_gets_no_cache_control, tests/api/test_client_files.py::test_an_api_answer_is_left_alone, tests/api/test_client_files.py::test_a_hashed_asset_is_served_and_cached_forever, tests/api/test_client_files.py::test_a_navigation_to_a_missing_chunk_gets_the_page_to_revalidate] [observed: `curl` against `uvicorn` with `RPG_TRACKER_CLIENT_DIR=client/build` at 1454e26 with this rule: a chunk answered `immutable` with `Accept: */*` and with `Accept: text/html`, the page under a missing chunk's name `no-cache`, a 304 for a chunk `no-cache`]
- The same address outside `/api` can answer a file, the page or a 404 depending on `Accept`, so every answer there carries `Vary: Accept`, and a cache keeps one answer per `Accept`. [pins: tests/api/test_client_files.py::test_an_answer_outside_the_api_varies_with_accept] That a shared cache must match the request's `Accept` before reusing such an answer is [unverified]: RFC 9111 section 4.1 would settle it, and was not read for this page.

### Base path

- `paths.base` must start, but not end, with `/`, or be empty. It is the path the app is served from, and links must carry it. [source: kit-config] (paths)
- The fallback page always uses absolute asset paths, whatever `paths.relative` says. [source: kit-spa] (Usage) [source: kit-config] (paths) The built page links `/_app/immutable/...`. [observed: `client/build/200.html` at e0c858d] With the default router, a build therefore works only at the root of its origin, unless `paths.base` names its sub-path at build time.
- `router.type: 'hash'` reads the route from `location.hash`; SSR and prerendering are then disabled, and links in the app must start with `#/`. SvelteKit recommends it only where `pathname` routing is not an option, for example a web server you do not control. [source: kit-router-types] (KitConfig, router.type)
- With hash routing, the fallback page computes its base in the browser, `new URL('.', location).pathname.slice(0, -1)`, instead of writing the configured one. [source: kit-render-source] (`base_expression`) Built that way, the client's chunks import each other by relative paths and contain no `/_app/` path; only the fallback page still links `/_app/...` absolutely. [observed: `npm run build` with `router: { type: 'hash' }`, SvelteKit 3.5.3, 18 December 2026]
- A hash-routed build refuses page options other than `load` in a universal module (`export const ssr = false` included) with `router_hash_page_options`. [observed: the same build failed on `src/routes/+layout.ts`, 18 December 2026]
- Vite's preview of a SvelteKit project serves SvelteKit's own output under `.svelte-kit/output/`, not the adapter's `build/`, so it never shows a step run on `build/` after `vite build`. [observed: the preview answered the unrewritten page while `client/build/index.html` held the rewritten one, 18 December 2026]
- This project builds with hash routing and rewrites the fallback page's `"/_app/` links to `"./_app/` after the build (`client/scripts/relative-fallback.ts`), so one build serves at the root or under any prefix that the proxy strips, provided the page is loaded at the prefix with its trailing slash: at `/tracker` the relative links resolve against `/`. Asserted by "the same build works under a path prefix and asks for nothing outside it" in `client/e2e/page.spec.ts`, which loads the build served by the server through a prefix-stripping proxy, and by `client/tests/scripts/relative-fallback.test.ts`. The design is in [architecture.md](../architecture.md), Client.

### Which requests get the page

- A missing script or stylesheet should answer 404, not the page: given HTML, a browser cannot run the module, and the old page cannot recover. FastAPI's frontend fallback is therefore sent only to GET or HEAD requests whose `Accept` names `text/html` or `application/xhtml+xml`; "Missing files like JavaScript, CSS, and images still return `404`." [source: fastapi-frontend] (Client-Side Routing) [pins: tests/api/test_client_files.py::test_a_missing_asset_is_a_404_not_the_page]
- An earlier version of `client_files.py` repeated that rule to choose the cache header from the request. It differed from FastAPI's on a quoted quality, `text/html;q="0"`, which it read as a navigation and FastAPI does not. [observed: both functions on 200,000 random `Accept` headers and a list of edge cases, at 1454e26] The cache rule now reads the answer instead, so nothing repeats FastAPI's private `_is_frontend_navigation_request`. [source: fastapi-frontend-source] (`_is_frontend_navigation_request`)
- Chromium sends `Accept: text/html,application/xhtml+xml,...` for a navigation and `*/*` for a module script and for the client's `fetch()` of `/api/version`. [observed: Playwright's `request.allHeaders()` on a load of `/` in Chromium against `uvicorn` with `RPG_TRACKER_CLIENT_DIR=client/build` at e0c858d]
- Through the server alone, a deep link and `/` load the page and its scripts with no page error, and the page reads `/api/version` from the same origin. [observed: the same setup, loading `/some/deep/link` and `/` at e0c858d, and `/` again at 1367ba1; the page showed the server's name and version] Since #262 the page's links to the build are relative: one level deep (`/foo`) the page loads and shows its home route, since the hash router reads only the hash; at `/a/b` it gets the page but not its scripts, and stays blank. [observed: headless Chromium on the hash-routed build, at the root and under `/tracker/`, 18 December 2026]

### FastAPI's `app.frontend()`

- `app.frontend(path, directory=..., fallback=..., check_dir=...)` serves a static build as low-priority routes: path operations are matched first, "so your API won't be affected". [source: fastapi-frontend] (Frontend) A wrong method on an API route still answers 405. [pins: tests/api/test_client_files.py::test_a_wrong_method_on_an_api_route_is_still_a_405]
- `fallback` accepts only `"auto"`, `"index.html"`, `"404.html"` or `None`. `"index.html"` is sent with status 200 to navigation requests, and `"404.html"` with status 404. `"auto"` picks `404.html` if present, otherwise `index.html`. [source: fastapi-frontend] (Client-Side Routing, Custom 404 Page, Fallback Auto) [source: fastapi-frontend-source] (`_FrontendRoute.__init__` and `_FrontendStaticFiles.get_response`) A build whose fallback is `200.html` gets 404 even at `/`. [observed: a spike calling `app.frontend` on `create_app()` with a directory holding `200.html` and one chunk, through Starlette's TestClient at e0c858d]
- Requests with other methods than GET or HEAD to a path only the frontend matches answer 404. [source: fastapi-frontend] (Client-Side Routing) [observed: `curl -X POST` to `/entries` at 1367ba1]
- The frontend route matches every path no path operation matched, `/api/...` included, so a browser navigation to an unknown API path gets the page with status 200. A request without HTML in its `Accept`, as the API client sends, still gets the JSON 404. [observed: the spike at e0c858d, and `curl` at 1367ba1]
- A dependency of the router `frontend()` is called on runs before its answer, and an `HTTPException` it raises replaces the file or the page. [source: fastapi-frontend] (Dependencies and Middleware) It runs for GET and HEAD only; any other method gets the 404 without it. [observed: a scratch script on `create_app()` with a one-page build, FastAPI 0.168.3, 23 December 2026: the dependency's 404 for a GET and a HEAD of `/api/nope`, the page for a GET of `/nope`, and FastAPI's own 404 for a POST of `/nope`] This project refuses `/api` there. [pins: tests/api/test_client_files.py::test_an_unknown_api_address_is_a_404_never_the_page, tests/api/test_client_files.py::test_under_a_root_path_an_unknown_api_address_is_still_not_the_page]
- With `check_dir=True`, a missing directory, or a missing `index.html` when `fallback="index.html"`, raises `RuntimeError` when the app is created. With `check_dir="auto"`, the default, the check becomes a warning when `FASTAPI_ENV=development`. [source: fastapi-frontend] (Check Directory) [source: fastapi-frontend-source] (`_FrontendStaticFiles.__init__`) [pins: tests/api/test_client_files.py::test_a_missing_build_stops_the_server_from_starting, tests/api/test_client_files.py::test_a_build_without_its_fallback_page_stops_the_server_from_starting]
- Neither the docs nor the spike show any `Cache-Control` on its answers; HTTP middleware applies to frontend responses. [source: fastapi-frontend] (Dependencies and Middleware) [observed: the spike at e0c858d]

## Where this project departs from the subject

- The fallback page is named `index.html` (`client/vite.config.ts`), against SvelteKit's advice, because `app.frontend()` takes no other name. The conflict SvelteKit warns of needs a prerendered home page, and the client prerenders nothing (hash routing disables prerendering; until #262 it was `ssr = false` in `src/routes/+layout.ts`). Prerendering a page later means renaming the fallback, and serving it some other way than `app.frontend()`.
- A browser navigation to an unknown path under `/api` gets a 404, not the client's page as `frontend()` would answer: a dependency of its router refuses every path under `/api` (#441; [Errors](../errors.md)).
- `ClientCacheControl` adds the headers `app.frontend()` does not set, as a middleware, because FastAPI applies HTTP middleware to frontend responses. It repeats the helper's rule for a navigation, which FastAPI keeps private; a FastAPI release that changes that rule needs `accepts_html` changed with it.
- `check_dir=True` rather than the default `"auto"`: a missing build or fallback page stops the server from starting, whatever `FASTAPI_ENV` says.

## Not covered

- How the owner's proxy and its login layer treat these headers: whether the proxy caches, strips `immutable`, or answers a navigation with a login redirect. Milestone 2 (Running at home) settles it with the first deployment.
- Whether a phone's home-screen web app honours `no-cache` on the fallback page as a browser tab does. Also settled by milestone 2's deployment.
- Compression of the build's files. Nothing compresses them today; a proxy may.
