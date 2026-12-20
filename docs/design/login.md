# Login

The server learns who is asking in one of two ways, chosen by its settings when it starts (`whatshisname.api.serve.load_login`): the notebook's own login, when `WHATSHISNAME_OIDC_ISSUER` is set (The notebook's own login, below); else a developer's fixed name, when `WHATSHISNAME_DEV_USER` is set (Developer's run). The server does not start with neither, nor with both, and says which settings it needs.

A third, the proxy's name header (built for [#241](https://github.com/pvliesdonk/whatshisname/issues/241), milestone Running at home), was removed in [#283](https://github.com/pvliesdonk/whatshisname/issues/283), after the notebook's own login had been run on the owner's deployment and phone ([#284](https://github.com/pvliesdonk/whatshisname/issues/284), closed 19 December 2026), the order the roadmap set. It was never in a release, so its settings, `WHATSHISNAME_TRUSTED_PROXIES` and `WHATSHISNAME_USER_HEADER`, are simply no longer read (owner, #283).

## Developer's run

With `WHATSHISNAME_DEV_USER` set to a name that is not blank (`whatshisname.api.login.load_dev_login`), the server needs no login service: `FixedNameBackend` names every request as that user, from any peer and whatever headers it carries, so `GET /api/me` answers that name and nothing is refused. Built for [#244](https://github.com/pvliesdonk/whatshisname/issues/244).

It cannot be switched on in a deployment by accident: the server does not start when the name is set together with `WHATSHISNAME_OIDC_ISSUER`, and says so; nor on an address beyond this machine, so never in the image, which listens on `0.0.0.0`: with the name set, `--host` must be `localhost` or a loopback IP address (`whatshisname.api.serve.check_listening_address`), since anyone who reached the server would be that user. It may serve the client's build (`WHATSHISNAME_CLIENT_DIR`), on loopback: the browser tests serve the build that way, as the image does (owner, #283).

## Who is asking

Starlette's `AuthenticationMiddleware` runs first, with one backend ([reference](reference/starlette-authentication.md)): `LoginSessionBackend` under the notebook's own login, which names the user whose live login session the request's cookie holds (Login sessions, below), or `FixedNameBackend` in a developer's run. A request it names nobody for stays anonymous.

The server starts only through the `whatshisname` command, which runs uvicorn with proxy headers off, so no request can set the client address the application sees ([reference](reference/uvicorn-proxy-headers.md)). Nothing reads the client address; the notebook's own address comes from `WHATSHISNAME_PUBLIC_URL`, never from the request.

## Telling the client

`GET /api/me` answers `{"name": "<name>"}`, the `display_name` the backend set: under the notebook's own login, the name its login session holds; in a developer's run, the fixed name. The page shows it as "Logged in as" the name ([#243](https://github.com/pvliesdonk/whatshisname/issues/243); architecture, Client).

A 401 to any call the page makes means its login has ended ([#282](https://github.com/pvliesdonk/whatshisname/issues/282)). The API client sees every answer in one place (an openapi-fetch `onResponse` middleware, [reference](reference/openapi-typescript-client.md)): a 401 gives the call the failure `login-ended`, not an error status, and marks the login as ended (`client/src/lib/login.svelte.ts`). The layout then says "Your login has ended." in an alert, with a link, "Log in again", that loads the page afresh rather than through the client's router: under the notebook's own login the server sends that page opening on to the login service (Without a login session, below). Before the link leaves, the page keeps its `#/...` address in the tab's session storage; the login service always returns the browser to the notebook's front page, and the page then goes back to the kept address once (SvelteKit's `goto`, replacing the front page in the history) and forgets it. Only an address starting with `#/` is kept or given back, so the server is never handed an address to return to, and a place kept in one tab does not reach another; a login finished in a different browser context (an in-app browser on a phone, say) lands on the front page. Once the login has ended, the front page no longer says who is logged in: the name it loaded stays out of view until the page loads afresh ([#294](https://github.com/pvliesdonk/whatshisname/issues/294)). Only a request that never arrived is shown as the server being unreachable. The page notices on its next call, and also asks `/api/me` whenever it is shown again (`visibilitychange` to `visible`: a tab switched back to, a phone's browser brought back), since today it makes no call after it loads; there is no timer, and nothing is asked while it is out of view ([reference](reference/browser-login-failure-modes.md)). Whether a phone fires that event when brought back is `[unverified]`: the check on the owner's phone ([#284](https://github.com/pvliesdonk/whatshisname/issues/284)) saw the notice after the server restarted, but did not single out this event.

## What is refused

`RequireLogin`, inside the authentication layer and outside everything else, refuses every anonymous request except to `/api/health`, `/api/openapi.json`, `/api/docs` and the tab's icon, `/favicon.svg` (`OPEN_PATHS`):

- under `/api`: 401, `{"detail": "Not logged in"}`, JSON;
- outside `/api` (the client's page and files): 401, `Not logged in`, plain text;
- both with `Cache-Control: no-store`, and never a redirect, so that the client tells a missing or ended login by its 401; under the notebook's own login a browser's page opening is the one exception (Without a login session, below);
- a WebSocket is closed with code 1008.

The API description (`/api/openapi.json`) and its page (`/api/docs`) answer without a login, under every login ([#266](https://github.com/pvliesdonk/whatshisname/issues/266), the owner's choice): they list routes and shapes that are public in the repository anyway, and no campaign data, and a program writing its own client can read them. Every route they list still needs a login. The tab's icon answers without a login too (#50, the owner's choice): Safari's engine asks for it with credentials "omit", so it may arrive without the login's cookie, and the icon is public in the repository ([reference](reference/browser-tab-icon.md)). Lifespan events pass through.

## Forged requests

A page on another site can make a logged-in browser send a request to the notebook, and the browser adds the notebook's login session cookie. `RefuseForgedRequests` (`whatshisname.api.forgery`), inside the login and outside everything else, refuses such a request when it could change something ([#281](https://github.com/pvliesdonk/whatshisname/issues/281)):

- a request whose method is not safe (anything but `GET`, `HEAD`, `OPTIONS` and `TRACE`, RFC 9110 §9.2.1) is refused unless it carries the header `X-Requested-With`, with any value but an empty one;
- it is refused too when it carries `Sec-Fetch-Site` with any value but `same-origin`: `same-site` included, so the owner's other services on sibling hosts count as foreign, and `none` included;
- the refusal is 403 with `Cache-Control: no-store`: `{"detail": "Not sent by the notebook's page"}` under `/api`, the same words as plain text elsewhere;
- a WebSocket and lifespan events pass; a request without a login is refused by the login first, with its 401.

The page's API client sends `X-Requested-With: whatshisname` on every call (openapi-fetch's `headers`, [reference](reference/openapi-typescript-client.md)). A page on another origin cannot add that header without the server's consent under CORS, and the server sends no CORS headers; a browser without Fetch Metadata is held by the header alone. This is RFC 10017 §6.1.3.3.2's custom header, with OWASP's Fetch Metadata rule as a second check ([reference](reference/browser-app-oauth-practice.md), CSRF defences); Starlette and FastAPI ship no such defence of their own ([reference](reference/starlette-authentication.md)). Logging out (Logging out, below) is the first request it guards.

## The notebook's own login

The server logs users in itself with OpenID Connect, against any login service that follows it, and keeps a login session of its own: decision [0005](../decisions/0005-own-login.md), design `docs/superpowers/specs/2026-12-19-own-login-design.md`, built for [#280](https://github.com/pvliesdonk/whatshisname/issues/280) (`whatshisname.api.oidc`, `whatshisname.api.login_sessions`). Authelia is the login service documented; it was first run against it on the owner's deployment and phone in [#284](https://github.com/pvliesdonk/whatshisname/issues/284).

### Its settings

Read by `whatshisname.api.oidc.load_oidc_login`:

| Variable | Meaning |
|---|---|
| `WHATSHISNAME_OIDC_ISSUER` | Required, except in a developer's run; setting it selects this login. The login service's issuer, an `https` address, exactly as its ID tokens carry it in `iss` (a trailing slash included, if the service has one); its discovery document is read from the issuer without a trailing slash followed by `/.well-known/openid-configuration`, on first use |
| `WHATSHISNAME_OIDC_CLIENT_ID` | Required. The client id registered with the login service |
| `WHATSHISNAME_OIDC_CLIENT_SECRET` | Required. The client's secret: the notebook is a confidential client |
| `WHATSHISNAME_PUBLIC_URL` | Required. The `https` address browsers open, path prefix included (`https://dnd.example.org/tracker`). The redirect address registered with the login service is this followed by `/api/login/callback`. It is a setting because the server runs with proxy headers off and sees `http` behind a TLS-ending proxy ([reference](reference/python-web-auth-libraries.md), Authlib's Starlette OAuth client) |
| `WHATSHISNAME_SESSION_IDLE_HOURS` | Whole hours without a request after which a login session ends. Default 168 (7 days) |
| `WHATSHISNAME_SESSION_MAX_HOURS` | Whole hours after the login after which a login session ends, used or not. Default 720 (30 days) |

The server does not start, and names the setting, when a required one is missing, an address is not plain `https` (another scheme, no host, a query or a fragment), or a timeout is not a whole number of hours above 0. The public address loses a trailing slash; the issuer keeps it. The defaults are long because a phone should meet the login service's page rarely; 30 days is NIST SP 800-63B's re-authentication bound at AAL1. They are revisited after first use.

### Logging in

- **`GET /api/login`** starts the code flow, through Authlib's Starlette client: PKCE with S256, a `state` and a `nonce`, scope `openid profile`, and redirects (302) to the login service's authorization address.
- **`GET /api/login/callback`** takes the browser back. It exchanges the code, authenticating with the client secret (HTTP basic) and sending the PKCE verifier, and Authlib checks the ID token: its signature against the service's published keys, its issuer, which must be the configured one (not merely the one the discovery document names), its audience, which must contain the client id, its expiry and its nonce. The notebook passes the issuer and audience checks to Authlib itself, since Authlib's own take the issuer from the discovery document and leave the audience to its `azp` rule ([reference](reference/python-web-auth-libraries.md)). It then asks the userinfo address for the same subject. On success it begins a login session (Login sessions, below) and answers 200 with a small page that moves on to `<public URL>/` (`<meta http-equiv="refresh">` and a link), not a redirect: a navigation the notebook's own page starts is same-site, so the `SameSite=Strict` login session cookie comes with it even when the login began with a link on another site. Whether that holds in the browsers used is `[unverified]`, settled by [#284](https://github.com/pvliesdonk/whatshisname/issues/284).
- **The login in progress** lives in Starlette's `SessionMiddleware`, where Authlib keeps the state, the verifier and the nonce: cookie `__Host-whatshisname-login`, `Secure`, `HttpOnly`, `SameSite=Lax` (it must come back on the return from the login service), `Path=/`, 10 minutes. It is signed with a key the process makes at start, so it holds nothing that outlives a restart and the operator keeps no second secret. Each start of a login empties it first, so a browser has one login in progress at a time: a login started earlier in another tab then ends in `mismatching_state`, and abandoned logins cannot pile up past the 4 KB a browser keeps of a cookie. The login session itself is never kept there.
- **The name shown** is the userinfo's `name`, else its `preferred_username`, else the same claims of the ID token; Authelia sends them at the userinfo address, not in the ID token ([reference](reference/authelia.md), Claims and the subject). The user is identified by the ID token's issuer and subject, never by the name.
- **When it fails**, the callback answers a page that says what failed and links to `/api/login` to start again, with no retry of its own and no login session: 400 for an error the login service sends back (such as `access_denied`, a refused consent) or refuses the code with (`invalid_grant`), a callback without a code (`missing_code`), a `state` that matches no login in progress in this browser (`mismatching_state`: a forged or replayed return, or a login started in another tab since), an ID token that fails a check, no ID token, a userinfo for another subject, or no name at all; 502 when the login service cannot be reached, or answers something Authlib cannot read (a page that is not JSON, a discovery document without an address it needs), at the start too. The page names the error only when it is a code of RFC 6749 or OpenID Connect Core (or Authlib's two); any other text a return carries is not shown. Each failure, and each stopped loop (below), is logged as a warning by `whatshisname.api.oidc` for the operator. An error the return carries (which anyone can send) is logged as its code and description, quoted and cut to 200 characters, so it cannot forge a log line; any other failure is logged with its exception. The notebook adds no code, token or login session id of its own to the entry.
- **A loop is stopped.** The callback records when a login completed in the login in progress; a new `GET /api/login` less than a minute later answers 409, saying the browser did not keep the notebook's login cookie, instead of redirecting again. The next one goes ahead.
- **The two routes** are open without a login and are left out of the API description: they are steps of a browser's login, reached by navigation, not calls the client makes. They do not check that a request is a navigation; the state, the PKCE verifier and the login-in-progress cookie are what protect the flow.

### Without a login session

`RequireLogin` refuses as described above (What is refused), with one difference: a browser opening a page outside `/api` without a live login session is sent to log in, `303` to `<public URL>/api/login`, with `Cache-Control: no-store`. A page opening is a `GET` with `Sec-Fetch-Mode: navigate`, or, from a browser that sends no Fetch Metadata, with an `Accept` naming `text/html`. Anything else, every request under `/api` included, is refused with 401 as before, so a script's or an asset's request never starts a login and the client tells an ended login by its 401 ([#282](https://github.com/pvliesdonk/whatshisname/issues/282)). A developer's run never redirects.

### Logging out

`POST /api/logout` logs the user out ([#286](https://github.com/pvliesdonk/whatshisname/issues/286)). Under the notebook's own login it ends the login session in the store at once (`LoginSessionStore.end`), empties the login in progress, so that logging in again at once is not taken for a loop (Logging in, above), and answers 204 with `Cache-Control: no-store` and the login session cookie cleared (`clear_login_session_cookie`, with the attributes the `__Host-` cookie was set with). The login service's own session stays, as the owner chose on #286; the notebook sends it nothing. A request without a live login session gets the 401 of What is refused, and a forged one the 403 of Forged requests. In a developer's run there is no login session to end: the route answers 404, `{"detail": "This login has no logout"}`. The route is in the API description under every login, so the client has one call for it. The front page offers a "Log out" button beside the name while someone is logged in, under both logins, as the owner chose on #286. It calls the route through the API client (`logOut`); on 204 the page names nobody and the layout says "You have logged out." with the same "Log in again" link as an ended login (Telling the client, above), and never goes to the login service by itself, which would log them straight back in. A 404 makes the page say "Logging out is not possible with this login."; a 401 is the ended login of Telling the client; any other failure says "Logging out failed."

## Login sessions

- **Temporary on purpose.** Login sessions live in the server's memory only and end when it restarts. Nothing about a user is stored: the domain's data will decide that, not the login.
- **A login session** belongs to an `Identity`: the login service's issuer and subject, which identify the user, and the name shown. It is found by an id of 256 random bits (`secrets.token_urlsafe(32)`), a fresh one for every login, so an id chosen before a login is never the one after it.
- **When it ends.** `LoginSessionTimeouts` gives an idle timeout, counted from the login session's last request, and an absolute one, counted from its login, used or not; the two settings above give them. Looking a login session up counts as a use of it. A login session past either is gone: looking it up fails and drops it, and making a login session drops every ended one. The clock is `time.monotonic`, a parameter for tests.
- **The cookie.** `set_login_session_cookie` puts the id in `__Host-whatshisname-session`: `Secure`, `HttpOnly`, `SameSite=Strict`, `Path=/` and no `Domain`, so it covers the whole host and only it, and `Max-Age` the absolute timeout, so that closing a home-screen app does not end the login ([reference](reference/browser-app-oauth-practice.md), Session cookies).
- **Who is asking.** `LoginSessionBackend`, a Starlette authentication backend, names the user whose live login session the request's cookie holds, as a `LoggedInUser` whose `display_name` is the name; a request without the cookie, with an id the store does not know, or with an ended login session stays anonymous.

## Where it runs

| Launch | Login | Name |
|---|---|---|
| The image, through `compose.yaml` | the notebook's own (`WHATSHISNAME_OIDC_*` from the operator's environment); the server does not start without it, and refuses a fixed name beyond loopback | from the user's login session |
| `make image-check` | the notebook's own, with a stand-in login service under a reserved name that starting never reaches | none: it checks that a call without a login is refused and a page opening is sent to log in; then, in process inside the container, that the page behind a fixed name is the build's `index.html`; and that the image started with `WHATSHISNAME_DEV_USER` refuses to start |
| `make serve-api` | a developer's fixed name | `WHATSHISNAME_DEV_USER=dev` (`DEV_USER=...` picks another): every request, the client's dev server's included |
| Browser tests | a developer's fixed name, on loopback, for both servers, the one serving the client's build included | `WHATSHISNAME_DEV_USER=browser-test` |
| In-process tests | `AS_DEVELOPER`, or `WITHOUT_A_LOGIN_SESSION` for a request without a login (`tests/support/login.py`), except the tests of the notebook's own login itself | `DevLogin(name="alice")`, or nobody |
