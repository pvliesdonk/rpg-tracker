# Forged requests, logging out and the open API description: a stack of three

The last three features of A login of its own (milestone 13) before the proxy login is removed (#283), built as one stack, bottom first. Each PR ends with the same task: pass the gates in `AGENTS.md`, run the `self-reviewing` skill against the PR's base, fix or justify every finding, push, and open the PR as a draft with `--base <base>`.

## 1. `feat(server): refuse a request that changes something unless the notebook's page sent it`

Branch `feat/forged-requests`, base `main`. Closes #281.

- A middleware, `RefuseForgedRequests` (`src/rpg_tracker/api/forgery.py`), inside the login and outside everything else: a request whose method is not safe (RFC 9110: anything but `GET`, `HEAD`, `OPTIONS`, `TRACE`) is refused with 403 unless it carries `X-Requested-With`, and also when its `Sec-Fetch-Site` is present and is not `same-origin`. JSON under `/api`, plain text elsewhere, `Cache-Control: no-store`. WebSockets and lifespan pass.
- Under both logins and the developer's run, so a refusal for a missing login stays a 401 (the login answers first).
- The server sends no CORS headers (no `CORSMiddleware`).
- The client sends `X-Requested-With: rpg-tracker` on every call, through openapi-fetch's `createClient` `headers`.
- Tested before a write route exists with a small application around the middleware, and through `create_app` with a `POST` to a `GET` route: 403 without the header, 405 with it.
- Docs: `docs/design/login.md` (Forged requests), threat model T16 (and the WebSocket handshake left for Live between devices), references (openapi-fetch `headers`; Starlette has no CSRF middleware), `log.md`.

Done: not yet.

## 2. `feat: let a logged-in person log out`

Branch `feat/log-out`, base `feat/forged-requests`. Closes #286.

- `POST /api/logout` under the notebook's own login only: ends the session in the store, clears the session cookie, answers 204; passes the forged-request defence. Without a live session, 401 as everywhere.
- The front page shows a "Log out" button. After logging out, the page says "You have logged out." with "Log in again" (owner, 19 December 2026); it does not go to the login service by itself.
- Under the proxy login and the developer's run, the route does not exist (404) and the page says that logging out is not possible there (owner: the button is always shown, until #283).
- Docs: `docs/design/login.md`, threat model T15, `architecture.md` if the client's table changes.

Done: not yet.

## 3. `feat(server): open the API description without a login`

Branch `feat/open-api-description`, base `feat/log-out`. Closes #266.

- `/api/openapi.json` and `/api/docs` join `OPEN_PATHS` under every login.
- Threat model T1 changes with it; T2 does not widen (owner, 18 December 2026).
- Under the proxy login the forward-auth rule in front still asks for a login until #283.
- Docs: `docs/design/login.md` (What is refused), README where it says the description needs a login.

Done: not yet.
