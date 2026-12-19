# Forged requests, logging out and the open API description: a stack of four

The last three features of A login of its own (milestone 13) before the proxy login is removed (#283), built as one stack, bottom first. Each PR ends with the same task: pass the gates in `AGENTS.md`, run the `self-reviewing` skill against the PR's base, fix or justify every finding, push, and open the PR as a draft with `--base <base>`.

## 1. `feat(server): refuse a request that changes something unless the notebook's page sent it`

Branch `feat/forged-requests`, base `main`. Closes #281.

- A middleware, `RefuseForgedRequests` (`src/rpg_tracker/api/forgery.py`), inside the login and outside everything else: a request whose method is not safe (RFC 9110: anything but `GET`, `HEAD`, `OPTIONS`, `TRACE`) is refused with 403 unless it carries `X-Requested-With`, and also when its `Sec-Fetch-Site` is present and is not `same-origin`. JSON under `/api`, plain text elsewhere, `Cache-Control: no-store`. WebSockets and lifespan pass.
- Under both logins and the developer's run, so a refusal for a missing login stays a 401 (the login answers first).
- The server sends no CORS headers (no `CORSMiddleware`).
- The client sends `X-Requested-With: rpg-tracker` on every call, through openapi-fetch's `createClient` `headers`.
- Tested before a write route exists with a small application around the middleware, and through `create_app` with a `POST` to a `GET` route: 403 without the header, 405 with it.
- Docs: `docs/design/login.md` (Forged requests), threat model T16 (and the WebSocket handshake left for Live between devices), references (openapi-fetch `headers`; Starlette has no CSRF middleware), `log.md`.

Done: #298.

## 2. `feat(server): let a logged-in person log out`

Branch `feat/log-out-server`, base `feat/forged-requests`. Refs #286. #286 touches eight source files, past the five-file limit, so the server and the page are two PRs.

- `POST /api/logout`, in the API description under every login. Under the notebook's own login it ends the session in the store, empties the login in progress (so logging in again at once is no loop), clears the session cookie and answers 204; it passes the forged-request defence. Without a live session, 401 as everywhere.
- Under the proxy login and the developer's run it answers 404, `{"detail": "This login has no logout"}` (owner: the button is always shown, until #283).
- Docs: `docs/design/login.md` (Logging out), threat model T15.

Done: not yet.

## 3. `feat(client): offer a logged-in person a way to log out`

Branch `feat/log-out-page`, base `feat/log-out-server`. Closes #286.

- The front page shows a "Log out" button beside the name. After logging out, the layout says "You have logged out." with "Log in again" (owner, 19 December 2026); it does not go to the login service by itself.
- A 404 makes the page say that logging out is not possible with this login.
- Docs: `docs/design/login.md`, `architecture.md`'s Client table if it changes.

Done: not yet.

## 4. `feat(server): open the API description without a login`

Branch `feat/open-api-description`, base `feat/log-out-page`. Closes #266.

- `/api/openapi.json` and `/api/docs` join `OPEN_PATHS` under every login.
- Threat model T1 changes with it; T2 does not widen (owner, 18 December 2026).
- Under the proxy login the forward-auth rule in front still asks for a login until #283.
- Docs: `docs/design/login.md` (What is refused), README where it says the description needs a login.

Done: not yet.
