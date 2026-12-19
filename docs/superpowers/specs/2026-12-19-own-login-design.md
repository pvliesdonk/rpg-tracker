# People log in to the notebook itself (#280): design

Status: written by the agent on 19 December 2026 from the decisions refined into [#280](https://github.com/pvliesdonk/rpg-tracker/issues/280); the items marked `derived` are the agent's proposals, left to this design by the issue, for the owner to accept or change on the pull requests. Milestone: A login of its own. Options paper: `docs/superpowers/specs/2026-12-18-web-api-auth-options.md`, option B.

## Intent

The notebook has no login of its own: a person is whoever the reverse proxy names in a header, and the session behind that name is the login service's forward-auth cookie (`docs/design/login.md`). The owner asked for "a standards compliant best practices approach" and chose option B: the server is an OpenID Connect client of the login service and keeps a session of its own.

## Goals

- A page request without a login is sent to the login service; the person comes back logged in to the notebook, recognised by name.
- The session is the server's: it has an idle and an absolute timeout, and the server can end it.
- It works with any OpenID Connect provider; Authelia is the one documented and tried.
- It can be switched on on the owner's deployment on its own: forward-auth comes off the notebook's route in one step.

## Non-goals

- Logging out: #286. A forged request from another site: #281. The page's handling of an ended login: #282. Removing the proxy-header login: #283. Clients outside a browser: #278.
- Storing anything about a person (issue, `stated`). Sessions live in memory and end when the server restarts; this is temporary and fixes nothing for the domain (the owner: "I want the actual (domain) data to lead it's design, not a security feature").
- A login page of the notebook's own, passwords, refresh tokens, or the login service's access token after login.

## Anti-goals

This fails, even if the tests pass, if:

- the session can be kept beyond its absolute timeout, or a session id chosen before the login is the one after it (fixation);
- an ID token is accepted without its signature, issuer, audience, expiry and nonce checked, or a login is accepted with no ID token at all;
- a person is identified by username instead of issuer and subject;
- the API answers a missing or ended login with anything but 401 (a redirect under `/api` stays reserved: `docs/design/threat-model.md`, design rules);
- the proxy-header login or the developer's run changes behaviour.

## Settled in refinement (`stated`)

From the issue: identity is issuer plus subject; the name shown is the `name` claim, else `preferred_username`; sessions live only in memory; idle and absolute timeouts are operator settings; the session cookie follows `docs/design/reference/browser-app-oauth-practice.md`, starting at `SameSite=Strict` and falling back to `Lax`, with the reason recorded, only if Strict does not survive the return from the login service; it covers the whole host; decision record 0005 records the change; the proxy-header login stays selectable beside this one until #283.

## Proposed (`derived`)

### Choosing the login

`RPG_TRACKER_OIDC_ISSUER` set and not blank selects this login. The server does not start when it is set together with `RPG_TRACKER_TRUSTED_PROXIES` or `RPG_TRACKER_DEV_USER`, and says which, the way the developer's run already refuses its combinations. Neither set: the proxy login, as today.

### Settings

| Variable | Meaning | Default |
|---|---|---|
| `RPG_TRACKER_OIDC_ISSUER` | The provider's issuer URL; its discovery document is at `<issuer>/.well-known/openid-configuration`. `https` only | required |
| `RPG_TRACKER_OIDC_CLIENT_ID` | The client id registered with the provider | required |
| `RPG_TRACKER_OIDC_CLIENT_SECRET` | The client's secret (a confidential client; RFC 10017 §6.1.3.1) | required |
| `RPG_TRACKER_PUBLIC_URL` | The address people open, with the path prefix: `https://dnd.example.org/tracker`. The redirect URI is built from it, not from the request, because the server runs with proxy headers off and sees `http` behind a TLS-ending proxy (`python-web-auth-libraries.md`). `https` only | required |
| `RPG_TRACKER_SESSION_IDLE_HOURS` | Hours without a request after which a session ends | 168 (7 days) |
| `RPG_TRACKER_SESSION_MAX_HOURS` | Hours after login after which a session ends, used or not | 720 (30 days) |

The timeout defaults: the issue asks for long sessions on a phone, which meets the login service's portal rarely; 30 days is NIST SP 800-63B's re-authentication bound at AAL1, and a week idle covers a weekly game. Sessions end at a restart anyway. Revisited after first use (issue).

### Routes

Both under `/api`, because the client owns every path outside it, and both answer only navigations:

- `GET /api/login` starts the code flow (PKCE S256, `state`, `nonce`; scope `openid profile`) and redirects to the provider.
- `GET /api/login/callback` is the redirect URI: `<public URL>/api/login/callback`. It checks the answer, fetches the userinfo, makes a fresh session and sets its cookie.

They are left out of the API description: they are steps of a browser's login, not calls the client makes.

### Two cookies

- **The login in progress** is Starlette's `SessionMiddleware`, which Authlib keeps `state`, the PKCE verifier and the nonce in: `__Host-rpg-tracker-login`, `Secure`, `HttpOnly`, `SameSite=Lax` (it must come back on the return from the provider), 10 minutes. Its signing key is random per process: it holds nothing that must outlive a restart, so the operator has no second secret to keep.
- **The session** is an id only, in the server's memory behind it: `__Host-rpg-tracker-session`, `Secure`, `HttpOnly`, `SameSite=Strict`, `Path=/`, no `Domain`, `Max-Age` the absolute timeout (a cookie that ends with the browser session would not outlive a home-screen app being closed). The id is 256 random bits from `secrets`. A session is never kept in `SessionMiddleware`'s cookie, which the server cannot end.

`__Host-Http-` is not used: which browsers enforce it is `[unverified]` in the reference, and `__Host-` already brings `Secure`, `Path=/` and no `Domain`.

### Returning from the provider

The return arrives at the callback through a chain of redirects. A navigation that began on another site (a link in a chat app) keeps its cross-site mark through the whole chain, and a `Strict` cookie set on the callback would then not come back on a redirect to the page, which would send the browser to log in again, forever. So the callback answers with a small page that moves on to the notebook itself (`<meta http-equiv="refresh">` and a link): a new navigation started by the notebook's own page, which is same-site. Whether that holds in the browsers used is `[unverified]`, settled by #284.

If it does not hold, the loop ends anyway: `/api/login` records in the login-in-progress cookie when a login last completed, and a new start within a minute of it answers a plain page saying the browser did not keep the notebook's login, instead of redirecting again.

### Which requests are sent to log in

Under this login, a request without a session is sent to `/api/login` (`303`, to the public URL) only when it is a `GET` outside `/api` that is a navigation: `Sec-Fetch-Mode: navigate`, or, when the browser sends no Fetch Metadata, an `Accept` naming `text/html`. Everything else is refused as today: 401, JSON under `/api`, plain text elsewhere. A script's or an asset's request never starts a login, so parallel requests cannot overwrite each other's login in progress.

### Sessions

An in-memory store: a session holds the issuer, the subject, the name, when it was made and when it was last used. A request with a valid id updates its last use. A session past either timeout is gone, as is an id the store does not know. Expired sessions are dropped whenever a session is made. The clock is a parameter, for tests.

### The callback's failures

The provider answering an error (the person refused consent: `access_denied`), a `state` that matches no login in progress, an ID token that fails its checks, a userinfo whose `sub` differs from the ID token's (OpenID Connect Core §5.3.2), no name in either claim, or a provider that cannot be reached: each answers a plain 4xx or 502 page that says what failed and offers to start again, with no automatic retry. Nothing about the failure is put in the session.

### The name

The userinfo answer's `name`, else its `preferred_username`; the ID token's own claims when the userinfo has neither. Authelia sends identity claims at the userinfo endpoint, not in the ID token, unless a claims policy says otherwise (`authelia.md`, Claims and the subject).

## The stack

Three pull requests, each `Refs #280`, the last `Closes #280` (plan: `docs/superpowers/plans/2026-12-19-own-login.md`):

1. `feat(server): keep login sessions in the server's memory` — the store and the backend that reads the session cookie, with this design and decision record 0005.
2. `feat(server): log people in with OpenID Connect` — the settings, the routes, the choice of login, the redirect of navigations.
3. `feat(deploy): run the image with the notebook's own login` — `compose.yaml` and the README's Traefik and Authelia section: the client registration and forward-auth taken off the route.
