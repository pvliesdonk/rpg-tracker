# The server knows who is asking (#241) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The server believes the proxy's name header only from configured proxy addresses, refuses everything else but a bare health answer, refuses to start unconfigured, and tells the client who is asking.

**Architecture:** Starlette's `AuthenticationMiddleware` with a header backend attaches the person to each request; a small `RequireLogin` layer inside it refuses anonymous requests except `GET /api/health`. The server starts through a command of its own that runs uvicorn with proxy headers off, so the address the backend checks is the connection's own peer.

**Tech Stack:** FastAPI 0.168, Starlette 1.10, uvicorn 0.57, Pydantic, pytest with size marks, httpx2's `ASGITransport` (its `client=` argument sets the peer address), Playwright, Docker Compose.

**Spec:** `docs/superpowers/specs/2026-12-18-proxy-login-design.md`

## Global Constraints

- Environment variables: `RPG_TRACKER_TRUSTED_PROXIES` (required; comma-separated address ranges) and `RPG_TRACKER_USER_HEADER` (default `Remote-User`).
- Without a login only `GET /api/health` answers, with `{"status": "up"}` and nothing else.
- A refusal is 401 with `Cache-Control: no-store`; under `/api` its body is JSON (`{"detail": "Not logged in"}`), elsewhere plain text. Never a redirect.
- The server refuses to start when `RPG_TRACKER_TRUSTED_PROXIES` is unset, empty, unparsable or contains a range of prefix length 0; the message names the variable.
- Nothing is stored. Domain code (`src/rpg_tracker/domain/`) is untouched.
- Every route function's name is its operation id; after a route change run `make api-client` and commit `client/src/lib/api/generated/schema.ts` (the `changing-the-api` skill).
- Every new test carries a size mark; small tests open no socket, thread or subprocess (`tests/support/size_guard.py`).
- Docstrings Google-style, type hints on every signature, SPDX header lines on new source files.
- Four pull requests, one at a time, in task order (the `stacking-prs` skill): PR 1 is Task 1; PR 2 is Tasks 2–3; PR 3 is Tasks 4–6; PR 4 is Task 7. Each passes `make check` and the `self-reviewing` skill before its push, carries `Refs #241`, and the last carries `Closes #241`.

## Review Focus

1. A request whose `X-Forwarded-For` names a trusted address, from an untrusted peer, through a real uvicorn: must be refused. Pinned in Task 6, Step 8 (medium).
2. The name header sent twice, or blank: must be refused, not resolved to one of the values. Pinned in Task 6, Step 1.
3. A peer that reaches the server as an IPv4-mapped IPv6 address (`::ffff:10.0.0.5`) while the range is IPv4: must match as its IPv4 address. Pinned in Task 6, Step 1.
4. A trusted range of `0.0.0.0/0` or `::/0`, which would trust everyone: must stop the start. Pinned in Task 5, Step 1.
5. A peer address uvicorn cannot give (a Unix socket, `client` is `None`): must be refused. Pinned in Task 6, Step 1.

---

## PR 1 — `feat(server): answer a bare health check`

### Task 1: The health route and the image's health check

**Files:**
- Modify: `src/rpg_tracker/api/schemas.py`, `src/rpg_tracker/api/app.py`, `Dockerfile:48-49`
- Regenerate: `client/src/lib/api/generated/schema.ts`
- Test: `tests/api/test_health.py`
- Docs: `docs/design/architecture.md` (Server's route list; Image's health-check sentence)

**Interfaces:**
- Produces: `class Health(BaseModel): status: Literal["up"]`; route `GET /api/health`, function `read_health() -> Health`. Task 6 exempts exactly this path.

- [ ] **Step 1: Write the failing test** in `tests/api/test_health.py` (small, anyio, uses the `client` fixture):

```python
async def test_health_says_only_that_the_server_is_up(client: httpx2.AsyncClient) -> None:
    response = await client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "up"}
```

- [ ] **Step 2: Run it.** `uv run pytest tests/api/test_health.py -v` → FAIL (404).
- [ ] **Step 3: Implement** `Health` in `schemas.py` and `read_health` in `create_app`, registered before `read_version`.
- [ ] **Step 4: Run it.** Same command → PASS.
- [ ] **Step 5: Point the image at it.** In `Dockerfile`, the `HEALTHCHECK` URL becomes `http://127.0.0.1:8000/api/health`. Run `make image-check` → passes (needs Docker; if unavailable, say so in the PR).
- [ ] **Step 6: Regenerate the client's types.** `make api-client`; the diff of `schema.ts` adds `/api/health` and `Health` only.
- [ ] **Step 7: Docs.** `architecture.md`: the server answers `/api/health` and `/api/version`; the image's health check asks `/api/health`.
- [ ] **Step 8: Gates and commit.** `make format && make check`; commit `feat(server): answer a bare health check` with `-s`; `self-reviewing`; push; draft PR, `Refs #241`.

---

## PR 2 — `feat(server): start through a command that ignores forwarding headers`

### Task 2: Reference page on uvicorn's proxy headers

**Files:**
- Create: `docs/design/reference/uvicorn-proxy-headers.md`; update `docs/design/reference/index.md` and `log.md` as the skill says.

- [ ] **Step 1:** Run the `researching-references` skill on: what `proxy_headers` and `forwarded_allow_ips` (and `FORWARDED_ALLOW_IPS`) do to `scope["client"]` in uvicorn 0.57; whether the original peer survives anywhere in the scope; the defaults on the CLI and in `uvicorn.run`; how to turn it off. Local evidence to cite: `uvicorn/config.py` (defaults `127.0.0.1,::1`, wraps the app in `ProxyHeadersMiddleware`) and `uvicorn/middleware/proxy_headers.py:61` (overwrites `scope["client"]`).
- [ ] **Step 2:** `make references` passes.

### Task 3: The `rpg-tracker` command

**Files:**
- Create: `src/rpg_tracker/api/serve.py`
- Modify: `pyproject.toml` (`[project.scripts] rpg-tracker = "rpg_tracker.api.serve:main"`), `Dockerfile:52` (CMD), `Makefile:39` (`serve-api`), `client/playwright.config.ts:28` (server command)
- Test: `tests/api/test_serve.py`
- Docs: `README.md` (how the image starts; the quick look unchanged in behaviour), `docs/design/architecture.md` (Server: how it starts, and why proxy headers are off, linking the reference)

**Interfaces:**
- Produces: `def main(argv: Sequence[str] | None = None, run: Callable[..., None] = uvicorn.run) -> None` in `serve.py`. Arguments `--host` (default `127.0.0.1`) and `--port` (default `8000`). Calls `run(create_app(), host=..., port=..., proxy_headers=False)`. Task 6 changes what it passes to `create_app`.

- [ ] **Step 1: Write the failing test** (small; `run` is a stub that records its keyword arguments; the call is the behaviour):

```python
def test_the_command_starts_uvicorn_with_proxy_headers_off() -> None:
    calls: list[dict[str, object]] = []
    main(["--port", "8790"], run=lambda app, **kw: calls.append(kw))
    assert calls == [{"host": "127.0.0.1", "port": 8790, "proxy_headers": False}]
```

- [ ] **Step 2: Run it.** `uv run pytest tests/api/test_serve.py -v` → FAIL (no module).
- [ ] **Step 3: Implement** `main` with `argparse`; register the script; `uv sync`.
- [ ] **Step 4: Run it.** → PASS.
- [ ] **Step 5: Use it at every launch site.** `Dockerfile` CMD `["rpg-tracker", "--host", "0.0.0.0", "--port", "8000"]`; `Makefile` `serve-api`: `uv run rpg-tracker --port 8000`; Playwright: `uv run rpg-tracker --port 8790`.
- [ ] **Step 6: Verify.** `make test-browser` and `make image-check` pass.
- [ ] **Step 7: Docs, gates, commit.** As Task 1, Step 8: `feat(server): start through a command that ignores forwarding headers`, `Refs #241`.

---

## PR 3 — `feat(server): refuse requests that did not come through the proxy`

### Task 4: Reference pages on Starlette's authentication layer and Traefik forward-auth

**Files:**
- Create: `docs/design/reference/starlette-authentication.md`, `docs/design/reference/traefik-forward-auth.md`; update `index.md` and `log.md`.

- [ ] **Step 1:** `researching-references` on Starlette 1.10's `AuthenticationMiddleware`: what it sets for a backend returning `None` (`AuthCredentials()`, `UnauthenticatedUser()`), what `on_error` does, which scope types it touches (`http`, `websocket`; lifespan passes).
- [ ] **Step 2:** `researching-references` on Traefik's forward-auth: whether `authResponseHeaders` overwrites or removes a client-sent header of the same name, including when the login service's answer lacks it; `trustForwardHeader`. Record the answer as it bears on #245; this plan's code does not depend on it.
- [ ] **Step 3:** `make references` passes.

### Task 5: Login settings, required at start

**Files:**
- Create: `src/rpg_tracker/api/login.py`
- Test: `tests/api/test_login_settings.py`

**Interfaces:**
- Produces, in `login.py`:
  - `TRUSTED_PROXIES_VARIABLE = "RPG_TRACKER_TRUSTED_PROXIES"`, `USER_HEADER_VARIABLE = "RPG_TRACKER_USER_HEADER"`, `DEFAULT_USER_HEADER = "Remote-User"`
  - `class LoginSettingsError(ValueError)`
  - `@dataclass(frozen=True) class LoginSettings: trusted_proxies: tuple[IPv4Network | IPv6Network, ...]; user_header: str`
  - `def load_login_settings(environ: Mapping[str, str]) -> LoginSettings`

- [ ] **Step 1: Write the failing tests** (small; `environ` is a plain dict):
  - `test_ranges_and_default_header_are_read`: `{"RPG_TRACKER_TRUSTED_PROXIES": "10.0.0.0/8, ::1/128"}` → `trusted_proxies == (ip_network("10.0.0.0/8"), ip_network("::1/128"))`, `user_header == "Remote-User"`.
  - `test_the_header_name_can_be_set`: with `RPG_TRACKER_USER_HEADER = "X-Forwarded-User"` → that name.
  - `test_a_missing_or_unusable_range_stops_the_start`, parametrized over `{}` / `""` / `"not-an-address"` / `"10.0.0.1/8"` (host bits set) / `"0.0.0.0/0"` / `"::/0"`: `pytest.raises(LoginSettingsError, match="RPG_TRACKER_TRUSTED_PROXIES")`.
- [ ] **Step 2: Run.** `uv run pytest tests/api/test_login_settings.py -v` → FAIL.
- [ ] **Step 3: Implement** with `ipaddress.ip_network(part.strip(), strict=True)`; refuse prefix length 0; an empty header variable falls back to the default.
- [ ] **Step 4: Run.** → PASS.
- [ ] **Step 5: Commit** (part of PR 3; no push yet).

### Task 6: The header backend, the refusal layer, and the wiring

**Files:**
- Modify: `src/rpg_tracker/api/login.py`, `src/rpg_tracker/api/app.py`, `src/rpg_tracker/api/serve.py`, `scripts/export_openapi.py`
- Modify (one setting at every launch site): `client/playwright.config.ts` (`env` of the server, `extraHTTPHeaders: {'Remote-User': 'browser-test'}`, ready URL `/api/health`), `Makefile` (`image-check` sets `RPG_TRACKER_TRUSTED_PROXIES=127.0.0.1/32` for `docker compose up`; `IMAGE_CHECK` sends `Remote-User` on both requests; `serve-api` sets the same range), `compose.yaml` (`environment: RPG_TRACKER_TRUSTED_PROXIES: ${RPG_TRACKER_TRUSTED_PROXIES:?set the proxy's address range}`)
- Test: `tests/api/test_login.py`, `tests/api/conftest.py`, `tests/api/test_app.py`, `tests/api/test_client_files.py`, `tests/scripts/test_export_openapi.py`, `tests/api/test_serve.py`
- Docs: create `docs/design/login.md` (as built), link from `docs/design/architecture.md` and remove its "no login" lines; `docs/design/threat-model.md` (T1, T3, boundary 2, "What users can expect": re-examined, not copied); `README.md` (the setting a deployment needs; the quick look now needs `-e RPG_TRACKER_TRUSTED_PROXIES=…` and a browser cannot log in to it until #244)

**Interfaces:**
- Consumes: `LoginSettings`, `load_login_settings`, `LoginSettingsError` (Task 5); `read_health` path (Task 1); `main` (Task 3).
- Produces, in `login.py`:
  - `class ProxyHeaderBackend(AuthenticationBackend)`: `__init__(self, settings: LoginSettings)`; `async def authenticate(self, conn: HTTPConnection) -> tuple[AuthCredentials, SimpleUser] | None` → `(AuthCredentials(["authenticated"]), SimpleUser(name))` or `None`.
  - `class RequireLogin`: ASGI middleware; `__init__(self, app: ASGIApp, open_paths: frozenset[str])`.
  - `def add_login(app: FastAPI, settings: LoginSettings) -> None`: adds `RequireLogin(open_paths=frozenset({"/api/health"}))`, then `AuthenticationMiddleware(backend=ProxyHeaderBackend(settings))`, so authentication is outermost.
- Changes: `create_app(login: LoginSettings) -> FastAPI` calls `add_login` after the client-files middleware. `serve.main` calls `load_login_settings(os.environ)` and on `LoginSettingsError` exits with `SystemExit(str(error))` before `run`. `export_openapi.render` builds the app with `LoginSettings(trusted_proxies=(ip_network("127.0.0.1/32"),), user_header="Remote-User")`; the description does not depend on it. A test fixture `login_settings` in `tests/api/conftest.py` returns that same value; the `client` fixture sends `Remote-User: alice` by default.

- [ ] **Step 1: Write the failing backend and refusal tests** in `tests/api/test_login.py` (small; each builds `create_app(settings)` with `trusted_proxies=(ip_network("10.0.0.0/8"),)` and an `httpx2.ASGITransport(app=..., client=(peer, 1234))`):
  - `test_a_request_from_the_proxy_with_a_name_is_answered`: peer `10.0.0.5`, `Remote-User: alice`, `GET /api/version` → 200.
  - `test_a_request_is_refused_unless_it_comes_from_the_proxy_with_one_name`, parametrized: peer `192.0.2.1` with the header; peer `10.0.0.5` without it; peer `10.0.0.5` with `Remote-User: "  "`; peer `10.0.0.5` with the header twice (`[("Remote-User","alice"),("Remote-User","bob")]`) → each 401, `content-type` `application/json`, body `{"detail": "Not logged in"}`, `cache-control` `no-store`, no `location` header.
  - `test_an_ipv4_mapped_peer_matches_its_ipv4_range`: peer `::ffff:10.0.0.5` with the header → 200.
  - `test_a_peer_without_an_address_is_refused`: an ASGI call with `scope["client"] = None` (built with a plain scope dict and `RequireLogin` + `AuthenticationMiddleware` around a stub app) → 401.
  - `test_health_answers_without_a_login`: peer `192.0.2.1`, no header, `GET /api/health` → 200 `{"status": "up"}`.
  - `test_the_api_description_and_docs_are_refused_without_a_login`, parametrized over `/api/openapi.json`, `/api/docs` → 401.
  - `test_a_configured_header_name_is_the_one_believed`: settings `user_header="X-Forwarded-User"`; `Remote-User` alone → 401; `X-Forwarded-User: alice` → 200.
  - `test_a_websocket_without_a_login_is_closed`: `RequireLogin` around a stub app, scope type `websocket`, no user authenticated → sends `websocket.close` with code `1008`, stub never called.
- [ ] **Step 2: Run.** `uv run pytest tests/api/test_login.py -v` → FAIL.
- [ ] **Step 3: Implement** `ProxyHeaderBackend` (peer from `conn.client`; `ip_address`, unwrapping `.ipv4_mapped`; `conn.headers.getlist(header)` must have exactly one non-blank value, stripped), `RequireLogin` (passes non-`http`/`websocket` scopes and `open_paths`; refuses when `scope["user"].is_authenticated` is false: JSON `{"detail": "Not logged in"}` under `/api` — reuse `_is_api_path` from `client_files.py`, made public as `is_api_path` — else `PlainTextResponse("Not logged in")`, both 401 with `Cache-Control: no-store`), `add_login`, and the `create_app(login)` signature.
- [ ] **Step 4: Run.** → PASS.
- [ ] **Step 5: Follow the signature through the existing tests.** `conftest.py` gains `login_settings` and the default header; `test_app.py`, `test_client_files.py` (the page tests send the header from `127.0.0.1`), and `test_export_openapi.py` pass settings. Add to `test_client_files.py`: `test_the_page_is_refused_without_a_login` (medium, existing build in `tmp_path`, navigation without the header → 401 plain text, not the page). `uv run pytest tests -v` → PASS.
- [ ] **Step 6: The start-up refusal.** Add to `test_serve.py` (small): `test_the_command_does_not_start_without_the_proxy_range` — `monkeypatch.delenv("RPG_TRACKER_TRUSTED_PROXIES", raising=False)`, `pytest.raises(SystemExit, match="RPG_TRACKER_TRUSTED_PROXIES")`, and the `run` stub never called. Update the Task 3 test to set the variable. Run → PASS after wiring `serve.main`.
- [ ] **Step 7: Wire the launch sites** as listed under Files.
- [ ] **Step 8: The forwarding-header test through real uvicorn** (Review Focus 1). `tests/api/test_serve_process.py`, medium: pick a free port (bind a socket to port 0, read its port, close it); start `uv run rpg-tracker --port <port>` as a subprocess with `RPG_TRACKER_TRUSTED_PROXIES=10.0.0.0/8`; read its stderr line by line with a deadline (no sleep) until `Application startup complete`; send `GET /api/version` with `Remote-User: alice` and `X-Forwarded-For: 10.0.0.5` → 401; `GET /api/health` → 200; terminate the process in teardown. Run → PASS. Then confirm it guards: temporarily change `proxy_headers=False` to `True` in `serve.py`, run → FAIL (200), revert.
- [ ] **Step 9: Verify the whole path.** `make test-browser`, `make image-check` (with Docker), `make contract` (no API change expected in this PR) pass.
- [ ] **Step 10: Docs, gates, commit.** As Task 1, Step 8: `feat(server): refuse requests that did not come through the proxy`, `Refs #241`.

---

## PR 4 — `feat(api): tell the client who is asking`

### Task 7: The "who is asking" route

**Files:**
- Modify: `src/rpg_tracker/api/schemas.py`, `src/rpg_tracker/api/app.py`
- Regenerate: `client/src/lib/api/generated/schema.ts`
- Test: `tests/api/test_person.py`
- Docs: `docs/design/login.md`, `docs/design/architecture.md`

**Interfaces:**
- Consumes: `request.user.display_name` set by `ProxyHeaderBackend` (Task 6).
- Produces: `class Person(BaseModel): name: str`; route `GET /api/me`, function `read_current_person(request: Request) -> Person`. #243 calls it as `readCurrentPerson` in `client/src/lib/api/client.ts`; that call is not part of this plan.

- [ ] **Step 1: Write the failing test** (small, `client` fixture sends `Remote-User: alice`):

```python
async def test_the_api_names_the_person_asking(client: httpx2.AsyncClient) -> None:
    response = await client.get("/api/me")
    assert response.status_code == 200
    assert response.json() == {"name": "alice"}
```

- [ ] **Step 2: Run.** → FAIL (404).
- [ ] **Step 3: Implement** `Person` and `read_current_person`.
- [ ] **Step 4: Run.** → PASS. Its refusal without a login is already covered by Task 6's tests of the layer, not repeated here.
- [ ] **Step 5:** `make api-client`; the `schema.ts` diff adds `/api/me` and `Person` only.
- [ ] **Step 6: Docs, gates, commit.** `feat(api): tell the client who is asking`, `Closes #241`.
