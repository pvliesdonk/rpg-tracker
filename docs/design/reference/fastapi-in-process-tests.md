---
type: Reference
title: Testing a FastAPI application in-process
description: How FastAPI's and Starlette's documentation test an application, which of TestClient and httpx2's ASGITransport starts a thread, what this repository's small-test guard makes of each, and how lifespan, app exceptions, streamed bodies, cookies and configuration behave in such a test.
subject_version: "FastAPI 0.168.3, Starlette 1.11.2, httpx2 2.18.1, anyio 4.16.0, pytest 9.2.0; the size guard of test-practice 1.0.0"
valid_for: "FastAPI 0.168.x, Starlette 1.x, httpx2 2.x"
generated:
  by: process:researching-references
  at: 2026-12-22T18:15:00+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T18:26:00+01:00
status: stable
sources:
  - id: fa-testing
    title: FastAPI 0.168.3 docs, Testing (docs/en/docs/tutorial/testing.md)
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/tutorial/testing.md
    accessed: 2026-12-22
  - id: fa-async-tests
    title: FastAPI 0.168.3 docs, Async Tests (docs/en/docs/advanced/async-tests.md, docs_src/async_tests/app_a/test_main.py)
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/advanced/async-tests.md
    accessed: 2026-12-22
  - id: fa-testing-deps
    title: FastAPI 0.168.3 docs, Testing Dependencies with Overrides (docs/en/docs/advanced/testing-dependencies.md, docs_src/dependency_testing/tutorial001.py)
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/advanced/testing-dependencies.md
    accessed: 2026-12-22
  - id: fa-settings
    title: FastAPI 0.168.3 docs, Settings and Environment Variables, Settings in a dependency (docs/en/docs/advanced/settings.md, docs_src/settings/app02/test_main.py)
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/advanced/settings.md
    accessed: 2026-12-22
  - id: fa-testing-ws
    title: FastAPI 0.168.3 docs, Testing WebSockets (docs/en/docs/advanced/testing-websockets.md)
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/docs/en/docs/advanced/testing-websockets.md
    accessed: 2026-12-22
  - id: fa-src
    title: FastAPI 0.168.3 source, fastapi/routing.py and fastapi/dependencies/utils.py (run_in_threadpool for a function that is not a coroutine; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/fastapi/routing.py
    accessed: 2026-12-22
  - id: st-testclient-src
    title: Starlette 1.11.2 source, starlette/testclient.py and starlette/concurrency.py (read in .venv)
    resource: https://github.com/Kludex/starlette/blob/1.11.2/starlette/testclient.py
    accessed: 2026-12-22
  - id: st-errors-src
    title: Starlette 1.11.2 source, starlette/middleware/errors.py (ServerErrorMiddleware; read in .venv)
    resource: https://github.com/Kludex/starlette/blob/1.11.2/starlette/middleware/errors.py
    accessed: 2026-12-22
  - id: st-lifespan-doc
    title: Starlette 1.11.2 docs, Lifespan (docs/lifespan.md, Running lifespan in tests) and Test Client (docs/testclient.md)
    resource: https://github.com/Kludex/starlette/blob/1.11.2/docs/lifespan.md
    accessed: 2026-12-22
  - id: anyio-src
    title: anyio 4.16.0 source, anyio/from_thread.py (start_blocking_portal) and anyio/_backends/_asyncio.py (WorkerThread; read in .venv)
    resource: https://github.com/agronholm/anyio/blob/4.16.0/src/anyio/from_thread.py
    accessed: 2026-12-22
  - id: httpx2-asgi
    title: httpx2 2.18.1 source, httpx2/_transports/asgi.py (ASGITransport; read in .venv)
    resource: https://github.com/pydantic/httpx2/blob/v2.18.1/src/httpx2/httpx2/_transports/asgi.py
    accessed: 2026-12-22
---

# Testing a FastAPI application in-process

How a test calls this repository's FastAPI application without a server: the two clients the frameworks offer, which of them starts a thread and so what size a test using it can be under this repository's guard (`tests/support/size_guard.py`), and how the application's lifespan, its exceptions, streamed bodies, cookies and its configuration behave in such a test. The size rules themselves are in [test sizes, scopes and levels](test-sizes-and-levels.md); the login's own testing is in [the authentication building blocks](python-web-auth-libraries.md#testing-the-login-without-a-login-service).

## Scope

- Covers: Starlette's `TestClient` and httpx2's `ASGITransport` with `AsyncClient`; threads each starts, and FastAPI's thread pool for functions that are not coroutines; the size guard's answer to each; lifespan; app exceptions; streamed bodies; cookies across requests; `dependency_overrides` against arguments to an application factory; at which level a rule is tested.
- Does not cover: WebSocket tests beyond a note (the API has none); a real server in a subprocess (`tests/api/test_serve_process.py` does that, marked medium); asgi-lifespan's `LifespanManager`, which is not installed; databases.
- Depended on by: `tests/api/conftest.py` (the `client` fixture), the API tests under `tests/api/`, `src/whatshisname/api/oidc.py` (its login writes in the thread pool), and the `writing-tests` skill.

## Claims

### What the frameworks' documentation offers

- FastAPI's testing page tests through Starlette's `TestClient`, in plain `def` tests without `await`; `fastapi.testclient` is Starlette's, re-exported "just as a convenience". [source: fa-testing] (Using `TestClient`)
- That page says to install `httpx`; Starlette 1.11.2's `TestClient` imports `httpx2` first, and falls back to `httpx` with a `StarletteDeprecationWarning`. [source: fa-testing] (Using `TestClient`, note) [source: st-testclient-src] (module imports) Under this repository's `filterwarnings = ["error"]` that warning would fail the test; httpx2 is installed and httpx is not. [observed: `uv.lock` and `importlib.util.find_spec` in the project's environment, 22 December 2026]
- For async tests FastAPI's page uses `@pytest.mark.anyio` and `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`, because "By running our tests asynchronously, we can no longer use the `TestClient` inside our test functions." [source: fa-async-tests] (HTTPX; Example)
- FastAPI's WebSocket tests use `TestClient` in a `with` block. [source: fa-testing-ws]

### Which client starts a thread, and what the size guard makes of it

- `TestClient` reaches the application through an anyio blocking portal: each request enters `anyio.from_thread.start_blocking_portal` unless the client is already open in a `with` block, which keeps one portal. [source: st-testclient-src] (`TestClient._portal_factory`) `start_blocking_portal` "Start[s] a new event loop in a new thread", with `threading.Thread(...).start()`. [source: anyio-src] (`start_blocking_portal`)
- So a test marked `small` that uses `TestClient`, bare or in `with`, fails here with "small test started a thread (threading.Thread.start)". [observed: two scratch tests on FastAPI 0.168.3 and Starlette 1.11.2 under `tests/support/size_guard.py`, 22 December 2026] The same test marked `medium` passes.
- `ASGITransport` calls the application as a coroutine in the test's own event loop, building an `http` scope from the request. [source: httpx2-asgi] (`ASGITransport.handle_async_request`) A test marked `small` that calls an `async def` route through it passes the guard. [observed: the same scratch run] [pins: tests/api/test_version.py::test_version_reports_name_and_installed_version]
- FastAPI runs a route function or a dependency that is not a coroutine function in a thread pool (`run_in_threadpool`), which is `anyio.to_thread.run_sync` and starts a worker thread. [source: fa-src] (`routing.py`, `dependencies/utils.py` `solve_dependencies`) [source: st-testclient-src] (`concurrency.py` `run_in_threadpool`) [source: anyio-src] (`WorkerThread(Thread)`) An `async def` route can call `run_in_threadpool` itself, as the notebook's login does for its writes and to look a login session up: the event loop goes on answering, and what the function raises is raised where it is awaited. [pins: tests/api/test_login_database.py::test_the_server_answers_others_while_a_login_waits_for_a_write] [pins: tests/api/test_login_database.py::test_a_user_who_cannot_be_recorded_is_told_so_and_not_logged_in]
- So a small test through `ASGITransport` fails the guard on a `def` route, a `def` dependency, or a `def` function put in `dependency_overrides`, and passes with an `async def` override. [observed: four scratch tests, 22 December 2026] FastAPI's own settings example overrides with a plain `def get_settings_override()`. [source: fa-settings] (Settings and testing)
- Serving files with `app.frontend()` also starts a thread: a small test fetching a built file through `ASGITransport` failed the guard. [observed: a scratch test with a two-file build in `tmp_path`, 22 December 2026] This repository marks those tests `medium`. [pins: tests/api/test_client_files.py::test_a_hashed_asset_is_served_and_cached_forever]
- Together: an API test here is small only while everything the request runs through is a coroutine function and serves no file. The guard does not see disk access, by its own docstring. [observed: the runs above, and `tests/support/size_guard.py`]
- The API's 200 tests ran in 1.03 to 1.10 s on the development machine; the slowest step was the setup of the one test that starts the server as a subprocess (0.27 to 0.29 s), and no test call took more than 0.08 s. [observed: `uv run pytest tests/api --durations=8 -p no:randomly`, two runs at a42448d, 22 December 2026] The figures vary from run to run and grow with the suite.

### Lifespan

- `ASGITransport` sends no lifespan events: it builds only `http` scopes. [source: httpx2-asgi] An application's lifespan did not run for a request through it. [observed: a scratch app whose lifespan sets a flag]
- FastAPI's async-tests page says an application that "needs startup and shutdown to run" should wrap the client in asgi-lifespan's `LifespanManager` and pass `ASGITransport(app=manager.app)`. [source: fa-async-tests] (warning under In Detail)
- Starlette's pages say to use `TestClient` "as a context manager, to ensure that the lifespan is called"; it ran the lifespan only inside a `with` block, not for a bare request. [source: st-lifespan-doc] (Running lifespan in tests) [observed: the scratch app, with a medium test]
- Entering `app.router.lifespan_context(app)` in the test ran the lifespan with no thread, so a small test passed. [observed: the scratch app] Neither FastAPI's nor Starlette's pages read here mention `router.lifespan_context`. [source: fa-async-tests] [source: fa-testing] [source: st-lifespan-doc]
- This repository's application has a lifespan only when it is given a database, which it then closes at its stop; of the in-process tests only the login's give it one, whose lifespan does not run. [observed: `create_app` in `src/whatshisname/api/app.py`] [pins: tests/api/test_serve_process.py::test_a_stopped_server_has_closed_its_database]

### Exceptions, streamed bodies, cookies

- Starlette's `ServerErrorMiddleware` sends a 500 for an exception the application lets out, then raises it again. [source: st-errors-src] (`ServerErrorMiddleware.__call__`) `ASGITransport` lets that exception reach the test unless `raise_app_exceptions=False`, which gives the test the 500. [source: httpx2-asgi] (`raise_app_exceptions`) [observed: a route raising `RuntimeError`, both ways] `TestClient`'s `raise_server_exceptions` does the same. [source: st-testclient-src]
- `ASGITransport` collects every body part until the application says there is no more, and only then returns the response. [source: httpx2-asgi] (`body_parts`, `response_complete`) So an endless `text/event-stream` never gives a test its first event: `client.stream` against one returned nothing in two seconds and was cancelled. [observed: a scratch `StreamingResponse` that yields forever, under `anyio.move_on_after(2)`] How a live stream should be tested is in [Not covered](#not-covered); the stream itself is in [server-sent events](server-sent-events-resume.md).
- `ASGITransport` takes `root_path` and `client` for the scope. [source: httpx2-asgi] [pins: tests/api/test_docs_page.py::test_under_a_root_path_the_docs_and_the_description_name_the_prefix]
- httpx2's `AsyncClient` keeps cookies the application sets and sends them on later requests, but sends a `Secure` cookie only when `base_url` is `https`: on `http://testserver` a cookie set with `secure=True` was not sent back, on `https://testserver` it was. [observed: a scratch route setting a secure and a plain cookie, four base URLs] The notebook's login-session cookie is `Secure`, so its tests use an `https` base URL. [pins: tests/api/test_oidc_login.py::test_a_user_who_logs_in_is_recognised_by_name]

### Configuration: overrides or a factory's arguments

- `app.dependency_overrides` is a dict from the original dependency to its replacement; it replaces the dependency wherever it is used, and is reset by assigning `{}`. [source: fa-testing-deps]
- FastAPI's examples set overrides at module level on one application shared by every test, and suggest setting and resetting an override inside a test for a single test. [source: fa-testing-deps] (tutorial001.py; tip) [source: fa-settings]
- Its settings page reads settings through a dependency, `get_settings` with `@lru_cache`, "especially useful during testing, as it's very easy to override a dependency". [source: fa-settings] (Settings in a dependency)

### At which level a rule is tested

- FastAPI's testing pages test through the HTTP client only and say nothing on testing a rule below its route. [source: fa-testing] [source: fa-async-tests] [source: fa-testing-deps] The ported practice is to test each behaviour at the lowest level that can show it, and keep a higher test only for what the lower ones cannot cover. ([test sizes, scopes and levels](test-sizes-and-levels.md#the-level-at-which-to-test-a-behaviour-and-duplication-across-levels))
- This repository tests a rule in its own layer and the route through the application: the login sessions' timeouts on `LoginSessions` with a fake clock, the forged-request refusal on a bare Starlette application, the login through `create_app`. [observed: `tests/`, 24 December 2026] [pins: tests/storage/test_login_sessions.py::test_an_unused_login_session_ends_by_the_clock, tests/api/test_forgery.py::test_an_unsafe_request_without_the_header_is_refused, tests/api/test_oidc_login.py::test_a_user_who_logs_in_is_recognised_by_name]

## Where this project departs from the subject

- API tests use `ASGITransport`, not FastAPI's `TestClient`, so that they stay small (`tests/api/conftest.py`).
- The login's configuration is an argument of `create_app(login)`, and each test builds its own application; the client build's directory comes from the environment variable `WHATSHISNAME_CLIENT_DIR`, which tests set or remove with `monkeypatch` (`tests/api/conftest.py`). Nothing here reads settings through `Depends` and nothing uses `dependency_overrides`. [observed: `grep -rn "dependency_overrides\|Depends(" src tests` finds nothing, 22 December 2026] A plain `def` override starts a thread, so a test using one is medium (above).

## Not covered

- How to test a live event stream in-process: `ASGITransport` buffers it (above), and `TestClient`'s streaming was not tried. A scratch test of `TestClient.stream` against an endless stream would settle it.
- Whether asgi-lifespan's `LifespanManager` starts a thread, and so whether FastAPI's documented route for lifespan keeps a test small; it is not installed.
- WebSocket tests: `ASGITransport` builds only `http` scopes, so FastAPI's documented route is `TestClient`, which starts a thread. [source: httpx2-asgi] [source: fa-testing-ws] Not tried here.
