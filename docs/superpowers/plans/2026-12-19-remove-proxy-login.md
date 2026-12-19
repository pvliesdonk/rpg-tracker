# Removing the proxy login: a stack of two

Issue #283, the last feature of A login of its own (milestone 13). The owner's choices are on the issue (19 December 2026). Each PR ends with the same task: pass the gates in `AGENTS.md`, run the `self-reviewing` skill against the PR's base, fix or justify every finding, push, and open the PR as a draft with `--base <base>`.

## 1. `refactor: start the tests and the image check without the proxy login`

Branch `refactor/launches-off-proxy-login`, base `main`. Refs #283.

- The developer's fixed name may serve the client's build, still on loopback only (owner); `load_dev_login` no longer refuses `RPG_TRACKER_CLIENT_DIR`.
- The browser tests run both servers on `RPG_TRACKER_DEV_USER=browser-test`; the API export and the in-process tests build the application with `DevLogin`.
- `make image-check` runs the compose example under the notebook's own login with a stand-in login service under a reserved name that starting never reaches: the description answers, `/api/version` is 401, a page opening is a 303 to log in.
- Docs: `login.md` (Developer's run, Where it runs), threat model T13, README.

Done: pushed as #303.

## 2. `feat(server)!: remove the proxy login`

Branch `feat/remove-proxy-login`, base `refactor/launches-off-proxy-login`. Closes #283.

- Gone: `ProxyHeaderBackend`, `LoginSettings`, `load_login_settings`, `RPG_TRACKER_TRUSTED_PROXIES`, `RPG_TRACKER_USER_HEADER`, and their tests. A server with neither the notebook's own login nor a fixed name does not start. The removed settings were never released, so they are simply no longer read (owner).
- The compose example, the README (Behind Traefik and Authelia), `docs/design/` and the threat model (T3, T10 and the rest) describe one login.

Done: pushed as #304.
