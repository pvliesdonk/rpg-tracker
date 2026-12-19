# Login

The notebook has no login of its own. The owner's reverse proxy logs people in and passes the logged-in person's name on in a request header; the server believes that header only when the request arrived directly from the proxy, and refuses everything else but a bare health answer. Nothing about the person is stored: the name is the proxy's. Built for [#241](https://github.com/pvliesdonk/rpg-tracker/issues/241), milestone Running at home; the design it follows is `docs/superpowers/specs/2026-12-18-proxy-login-design.md`.

## Settings

Read from the environment by the `rpg-tracker` command when the server starts (`rpg_tracker.api.login.load_login_settings`):

| Variable | Meaning |
|---|---|
| `RPG_TRACKER_TRUSTED_PROXIES` | Required. The address ranges the proxy connects from, comma-separated (`172.18.0.5/32, 10.0.0.2/32`). Prefer the proxy's single address: a whole Docker network also holds its gateway, the address a client reaching a published port can arrive from. |
| `RPG_TRACKER_USER_HEADER` | The header the proxy puts the name in. Default `Remote-User`. |
| `RPG_TRACKER_DEV_USER` | For a developer's run without a proxy only: every request is from this name (Developer's run, below). |

The server does not start, and says which setting is wrong, when `RPG_TRACKER_TRUSTED_PROXIES` is unset or empty, is not an address range, has host bits set (`10.0.0.1/8`), or includes a range that would trust every address (`0.0.0.0/0`, `::/0`).

## Developer's run

With `RPG_TRACKER_DEV_USER` set to a name that is not blank (`rpg_tracker.api.login.load_dev_login`), the server needs no proxy and no proxy range: `FixedNameBackend` names every request as that person, from any peer and whatever headers it carries, so `GET /api/me` answers that name and nothing is refused. Built for [#244](https://github.com/pvliesdonk/rpg-tracker/issues/244).

It cannot be switched on in a deployment by accident: the server does not start when the name is set together with `RPG_TRACKER_CLIENT_DIR`, which the image always sets, or with `RPG_TRACKER_TRUSTED_PROXIES`, and says which. Nor does it start on an address beyond this machine: with the name set, `--host` must be `localhost` or a loopback IP address (`rpg_tracker.api.serve.check_listening_address`), since anyone who reached the server would be that person. A blank or unset name leaves the proxy login in force.

## Who is asking

Starlette's `AuthenticationMiddleware` runs first, with one backend, `ProxyHeaderBackend` ([reference](reference/starlette-authentication.md)). A request is from a person when:

- its connection's own peer address lies in one of the trusted ranges, an IPv4-mapped IPv6 address (`::ffff:10.0.0.5`) counting as its IPv4 address; and
- it carries the name header exactly once, with a value that is not blank.

The person is then a `SimpleUser` whose `display_name` is the header's value, read as UTF-8 from the raw bytes and stripped of surrounding spaces and tabs only (Starlette's own reading is latin-1, which would garble `Zoë`). Anything else (another peer, no peer address as behind a Unix socket, no name, a blank name, a name that is not UTF-8, the header twice) leaves the request anonymous. The header name is matched case-insensitively and exactly: `Remote_User` is a different header.

The peer address is the connection's own because the server starts only through the `rpg-tracker` command, which runs uvicorn with proxy headers off; otherwise a request from loopback could choose the address with `X-Forwarded-For` ([reference](reference/uvicorn-proxy-headers.md)). The server never reads `X-Forwarded-For`.

## Telling the client

`GET /api/me` answers `{"name": "<name>"}`, the `display_name` the backend set: what the proxy passed, stripped. The page shows it as "Logged in as" the name, and says the person is not logged in when this answers 401 ([#243](https://github.com/pvliesdonk/rpg-tracker/issues/243); architecture, Client).

## What is refused

`RequireLogin`, inside the authentication layer and outside everything else, refuses every anonymous request except `GET /api/health`:

- under `/api`: 401, `{"detail": "Not logged in"}`, JSON;
- outside `/api` (the client's page and files): 401, `Not logged in`, plain text;
- both with `Cache-Control: no-store`, and never a redirect: under `/api` a redirect is reserved for what an expired login looks like to the client;
- a WebSocket is closed with code 1008.

The API description (`/api/openapi.json`) and `/api/docs` are refused like everything else. Lifespan events pass through.

## What the proxy must do

The server's trust is only as good as the proxy's. With Traefik's ForwardAuth, the name header must be listed in `authResponseHeaders`: Traefik then removes any value of that header the client sent, and sets it only from the login service's answer ([reference](reference/traefik-forward-auth.md)). A header that is not listed passes through from the client. The README's "Behind Traefik and Authelia" shows the proxy's side with Authelia as the login service, which answers with the name in `Remote-User` ([reference](reference/authelia-forward-auth.md)); its access rule must come before any rule that lets the same address through, or the notebook answers everyone with its own 401.

## Sessions (not yet in use)

The notebook is getting a login of its own, with OpenID Connect and a session the server keeps, by decision [0005](../decisions/0005-own-login.md); the design is `docs/superpowers/specs/2026-12-19-own-login-design.md`, built for [#280](https://github.com/pvliesdonk/rpg-tracker/issues/280) in steps. The first step, `rpg_tracker.api.sessions`, keeps the sessions; nothing makes one yet, so the login above is unchanged.

- **Temporary on purpose.** Sessions live in the server's memory only and end when it restarts. Nothing about a person is stored: the domain's data will decide that, not the login.
- **A session** belongs to an `Identity`: the login service's issuer and subject, which identify the person, and the name shown. It is found by an id of 256 random bits (`secrets.token_urlsafe(32)`), a fresh one for every login, so an id chosen before a login is never the one after it.
- **When it ends.** `SessionTimeouts` gives an idle timeout, counted from the session's last request, and an absolute one, counted from its login, used or not; by default 7 and 30 days. Looking a session up counts as a use of it. A session past either is gone: looking it up fails and drops it, and making a session drops every ended one. The clock is `time.monotonic`, a parameter for tests.
- **The cookie.** `set_session_cookie` puts the id in `__Host-rpg-tracker-session`: `Secure`, `HttpOnly`, `SameSite=Strict`, `Path=/` and no `Domain`, so it covers the whole host and only it, and `Max-Age` the absolute timeout, so that closing a home-screen app does not end the login ([reference](reference/browser-app-oauth-practice.md), Session cookies).
- **Who is asking.** `SessionBackend`, a Starlette authentication backend, names the person whose live session the request's cookie holds, as a `LoggedInPerson` whose `display_name` is the name and whose `person` is the whole `Identity`; a request without the cookie, with an id the store does not know, or with an ended session stays anonymous.

## Where it runs

| Launch | Trusted range | Name |
|---|---|---|
| The image, through `compose.yaml` | `RPG_TRACKER_TRUSTED_PROXIES` from the operator's environment; compose stops until it is set | from the proxy |
| `make image-check` | `127.0.0.1/32`: it asks from inside the container | `Remote-User: image-check` |
| `make serve-api` | none | `RPG_TRACKER_DEV_USER=dev` (`DEV_USER=...` picks another): every request, the client's dev server's included |
| Browser tests | `127.0.0.1/32`, where Vite's preview passes `/api` on from | `Remote-User: browser-test`, added by Playwright |
| In-process tests | `127.0.0.1/32` (`tests/support/login.py`) | `Remote-User: alice` |
