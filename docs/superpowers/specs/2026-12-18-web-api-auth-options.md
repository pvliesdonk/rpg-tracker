# How the web client authenticates its API calls: options (#267)

Status: agent-authored proposal, 18 December 2026. The owner's answer, the same day: "I lean B and I agree with the different direction"; working B into the roadmap is a separate issue, so nothing below is yet a plan. Issue: [#267](https://github.com/pvliesdonk/rpg-tracker/issues/267), milestone Running at home.

This analysis starts from current practice and the available building blocks, and maps them onto this project only at the end of each option. The evidence is in five reference pages written for it:

- [Current best practice](../../design/reference/browser-app-oauth-practice.md): RFC 10017, RFC 9700, the OAuth 2.1 draft, RFC 6265bis, OWASP.
- [Authelia 4.39](../../design/reference/authelia.md): its forward-auth answers, its session cookie, its OpenID Connect provider.
- [Python building blocks](../../design/reference/python-web-auth-libraries.md): `fastapi.security`, Starlette sessions, Authlib, PyJWT, joserfc, fastapi-users.
- [SvelteKit login libraries](../../design/reference/sveltekit-auth-libraries.md): better-auth, Auth.js, Lucia, oidc-client-ts.
- [What a browser app sees when its login ends](../../design/reference/browser-login-failure-modes.md): `fetch`, `EventSource`, `WebSocket`, home-screen apps, the device grant.

A claim below without a link is from those pages; `[unverified]` marks what no source settled.

## 1. What current practice says

- RFC 10017 (BCP 212, August 2026) ranks three patterns for a browser app that uses OAuth, most secure first: a backend-for-frontend (BFF) that holds the tokens and gives the browser only a cookie; a token-mediating backend that obtains tokens and hands them to the browser; and the browser as an OAuth client itself. It strongly recommends the BFF for applications that handle personal data, and recommends against the browser client for them.
- For a frontend and its own backend on one domain, RFC 10017 §7.1 says OAuth between them "is often not needed": the application can use OpenID Connect for login and then its own server-side cookie session, protected as its BFF cookie is (`__Host-` style name, `Secure`, `HttpOnly`, `SameSite=Strict`, no `Domain`). The app today has neither half: the login and the session cookie are both the proxy's, and that cookie (`Domain=liesdonk.nl`, `SameSite=Lax`) is the kind the same section's rules and OWASP advise against.
- No pattern stops script running in the page from making requests through the user's browser (RFC 10017 §5.1.4). Cookie sessions only stop it from carrying tokens away; a browser client's tokens can be stolen and renewed by such a script.
- A cookie session needs a CSRF defence: SameSite is defence in depth only, and falls short when other hosts share the site. A custom request header with no CORS opened, a `Sec-Fetch-Site` check, or an `Origin` check are the recommended ones.
- A `Domain=liesdonk.nl` cookie, as Authelia sets, goes to every host under that domain, and any of them can set one. Every such host is same-site, so `SameSite=Lax` gives nothing against a sibling host.
- A `__Host-` cookie must have `Path=/`, so under `/tracker` it covers the whole host `dnd.liesdonk.nl`. RFC 10017 §9.4 calls one application per origin a best practice.
- Bearer tokens in a URL: RFC 6750 says SHOULD NOT, the OAuth 2.1 draft says MUST NOT. `EventSource` and the browser `WebSocket` cannot set an `Authorization` header.

## 2. The four options

Each option is described as it stands in the world, then what it changes here. "Q5" is the set of cross-cutting cases: expiry mid-use, long-lived connections, home-screen apps, clients outside a browser.

### A. Forward-auth for everything, hardened

The proxy logs people in; the app trusts `Remote-User` from the proxy's address, as today. Hardening adds what the evidence says is missing:

- **Expiry.** Authelia answers a request whose `Accept` excludes `text/html`, or an XHR, with a same-origin 401; otherwise with a 302 to its portal on another host, which `fetch` turns into a `TypeError`, the same thing a lost network gives. The `Accept` rule is in Authelia's source, not its docs. So the client sends `Accept: application/json` on every call and treats 401 as "login expired". Calling with `redirect: "manual"` turns any redirect another login service might send into an `opaqueredirect`, which also means expired; only a `TypeError` means unreachable.
- **CSRF.** The server refuses every unsafe method that lacks a custom header, or whose `Sec-Fetch-Site` is present and not `same-origin`, and sends no CORS headers.
- **Long-lived connections.** SSE: Authelia gives an `EventSource` request (`Accept: text/event-stream`) a 401, which fails the stream for good; the page sees a bare `error` event, then asks `/api/me` to tell expiry from a lost network. A connection is checked by the proxy only when it opens `[unverified]`. Forward-auth checks refresh Authelia's `inactivity` timer (5 minutes by default), and an open stream is one request, so the server should close each stream after less than the inactivity time; the reconnect then re-checks the login and keeps a reading-only device logged in. WebSocket is worse here: a refused handshake is close code 1006 with no status, the same as a lost network.
- **Home screen.** Since iOS 17.2 the app gets Safari's cookies once, when added, so a fresh Authelia login carries over at install. After expiry, reloading sends the app to Authelia's portal, a navigation outside the app's scope that iOS opens in an in-app browser; whether the cookie set there returns to the app is `[unverified]`. Since iOS 26 every site added to the home screen is a web app, so not shipping a manifest does not avoid the question. On Android the app shares Chrome's cookies.
- **Non-browser clients.** Authelia's forward-auth endpoint accepts an `Authorization` header: `Basic` with the user's own password by default, or, when enabled, a `Bearer` token issued by Authelia's own provider with the `authelia.bearer.authz` scope, under strict client rules (PAR, PKCE, explicit consent, `authorization_code` or `client_credentials` only). A token from `authorization_code` is checked as the consenting user; one from `client_credentials` has the subject `oauth2:client:<id>`, no person. Whether the proxy then passes the user's name as `Remote-User` for a bearer token is `[unverified]`; a request with such a token through the deployment would settle it. If it does, the app does nothing new; a program still needs a browser once to get its first token.

What it changes here: nothing in the deployment shape, one process (decision 0003 stands), the static client stands, `login.md` gains "Login expiry" and "Forged requests" sections, the threat model gains CSRF, expiry-looks-like-offline, stream-outlives-login and sibling-subdomain cookie entries. Identity: the app sees the username only, since Authelia's forward-auth headers carry no `sub` `[unverified]`: its proxy integration page lists the headers; not re-read for this.

Cost and maturity: a few dozen lines on each side, no new dependency. The weak points are outside the app and short of current practice: the session cookie is Authelia's, on the parent domain, with `SameSite=Lax` and Authelia's lifetimes (by default 5 minutes idle and 1 hour, unless "remember me" is ticked; the owner's values were not read); the app cannot make it narrower or longer.

### B. FastAPI as a backend-for-frontend, OIDC against Authelia, its own session

The app registers with Authelia as a confidential OpenID Connect client, runs the authorization code flow with PKCE itself, and then keeps its own session cookie. This is RFC 10017's first-ranked pattern, and the §7.1 shape for a same-domain app.

- **Building blocks.** Authlib 1.9.12's Starlette client does discovery, PKCE (S256), the nonce and ID-token validation. It keeps the flow's state in Starlette's `SessionMiddleware`, whose cookie is signed but not encrypted, holds the whole session as base64 JSON, defaults to `SameSite=Lax`, `Path=/`, no `Secure`, 14 days, and cannot be revoked server-side. So the session after login belongs in the app's database, the cookie carrying only an identifier: `__Host-` prefixed, `Secure`, `HttpOnly`, `SameSite=Strict` (or `Lax`, see below), `Path=/`. The app needs no Authelia access token after login, since it is the API it would call.
- **Redirect URI.** Authlib's examples build it with `request.url_for`, which, with proxy headers off as this server runs, gives `http://` behind a TLS-ending proxy. The public base URL becomes a setting.
- **Forward-auth.** This analysis derives, and Authelia's documentation neither says nor contradicts, that the app should not stay behind forward-auth: if it does, the proxy's login and its cross-origin redirects still decide every request, and the app's session adds a second expiry on top. So the proxy stops gating the app: trust boundary 2 (the proxy names the person) disappears, and boundary 1 (anyone who reaches the app) carries the whole login. SSO stays: Authelia's authorization endpoint reads the same portal session, so a person logged in elsewhere is not asked for a password, only, unless consent is pre-configured, for consent.
- **Expiry.** The app decides its session's lifetime, independent of Authelia's 5-minute inactivity and 1-hour expiration; it answers an expired session with its own 401 (`login.md` already reserves that). Re-login is a full-page navigation to Authelia and back.
- **CSRF.** The same custom-header and `Sec-Fetch-Site` rule as A. RFC 10017 asks for `SameSite=Strict`; Strict withholds a cookie on a navigation that arrives from another site, and Authelia's portal at `auth.liesdonk.nl` is the same site as `dnd.liesdonk.nl`, so the return from login should keep it. Whether a browser agrees, when the chain began on another site (a link in a chat app), is `[unverified]`; a browser test settles it, and `Lax` is the fallback.
- **Long-lived connections.** Same-origin cookie, so `EventSource` and `WebSocket` both carry it. The app checks the session at connect and can close the stream itself when the session ends, which A cannot.
- **Home screen.** Login still goes through Authelia's portal on another host, so the in-app-browser question of A remains `[unverified]`. What changes: the app's session can last weeks, so a phone meets the portal rarely, and the app controls how it opens the login (for example `window.open`, which iOS keeps inside the web app).
- **Non-browser clients.** The app is also a resource server for them: Authelia issues access tokens by device flow or client credentials, opaque by default, which the app validates by introspection (RFC 7662) against Authelia; no library in Python provides an ASGI resource protector for this, so it is a small dependency of the app's own. This is the "web login and API login separated" the owner asked for on #266.

What it changes here: still one process (0003 stands), static client stands, but the deployment changes (the proxy route loses forward-auth, Authelia gains a client registration and a secret, the app gains settings for issuer, client, secret and public base URL). It stores something new: sessions, which overturns Running at home's `stated` "this milestone stores nothing" if done there. It overturns the spec's non-goal "OIDC login inside the app" and its section 10 `header` default. Threat model: boundary 2 goes, boundary 1 carries the login; new assets (client secret, session table); new threats (session fixation on login, redirect-URI and state handling). Identity: `iss` plus `sub`, Authelia's only supported account link; its `sub` is a random UUID kept in Authelia's database, so losing that database changes every `sub` unless its identifiers were exported.

Cost and maturity: Authlib is maintained (1.9.12, 16 December 2026), BSD. The login routes, the session table and the introspection client are the app's to write and test, a few hundred lines. Authelia's OIDC provider is mature in 4.39; logout specs are not implemented.

### C. The single-page app as a public OIDC client, FastAPI as resource server

The browser runs the code flow with PKCE itself (oidc-client-ts 3.5.0, browser-only, no JS server), holds access and refresh tokens, and sends `Authorization: Bearer` to the API, which validates them.

- **Tokens in the page.** oidc-client-ts keeps tokens in `sessionStorage` by default, readable by any script on the page. RFC 10017 counts this pattern least secure and not recommended for personal data; OWASP says never to keep tokens in web storage. Refresh tokens for a public client must rotate; Authelia rotates them and gives public clients refresh tokens.
- **Validation.** Authelia's access tokens are opaque by default, so the API introspects each one (or caches the answer); JWT access tokens exist but Authelia discourages them and still checks them against storage. `fastapi.security` only extracts the header; validation is the app's.
- **Long-lived connections.** `EventSource` cannot send the token; the options are a token in the URL (OAuth 2.1: MUST NOT), a cookie (back to B), or reading SSE through `fetch` with a streamed body, which can set the header `[unverified]` as a pattern; no standard defines it. WebSocket: token in the first message, as OWASP suggests.
- **CSRF.** None needed for bearer tokens. CORS needed on Authelia's token endpoint (`cors.endpoints`).
- **Expiry.** A 401 from the API, then a silent refresh; when the refresh token is gone (90 minutes by default after the last refresh), a full login.
- **Home screen.** As B.
- **Non-browser clients.** Same resource-server path as the browser: one validation for both.

What it changes here: the proxy stops gating the app, as in B; the client gains an OIDC library and a token store; the server gains token validation; same overturned items as B except storage (no session table). Identity: `iss` plus `sub`, as in B. Against current practice for an app that handles a group's notes about real people.

Cost and maturity: oidc-client-ts 3.5.0 (March 2026, Apache-2.0) is maintained and has no Svelte wrapper; the server's introspection client is the app's own, as in B; Authelia's CORS settings must list the token endpoint.

### D. A SvelteKit server with better-auth or Auth.js as the BFF

The SvelteKit client gains a server (adapter-node), which does the login and holds the session; FastAPI sits behind it.

- **Libraries.** better-auth 1.7.31 is maintained and its Generic OAuth plugin can be an OIDC client of Authelia (`discoveryUrl`, PKCE; not tried against Authelia `[unverified]`); it wants a database of its own for users and sessions, and its SvelteKit integration is a `hooks.server.ts` handler. Auth.js now lives under the better-auth team in maintenance (security fixes), and `@auth/sveltekit` declares SvelteKit 1 and 2 only, not 3. Lucia, arctic and oslo are deprecated.
- **What FastAPI trusts.** Either a header from the Node server (forward-auth again, one hop inward) or a JWT from better-auth's JWT plugin, verified against its JWKS (EdDSA by default; PyJWT supports it; untried `[unverified]`).
- **Q5.** As B for expiry, CSRF and connections, if the Node server proxies the stream; as B for the home screen.

What it changes here: a Node process at runtime beside the Python one, overturning decision 0001's static client and "one image serves the API and the client's static files" in spirit, and adding a second writer or a second database beside SQLite, which decision 0003 avoided; the stack doubles its login code across two languages. Identity: better-auth's own user ids (its schema has `user`, `session`, `account` and `verification` tables; how its `account` row records Authelia's `sub` was not read `[unverified]`), so the data would key on a third system's ids. No gain over B that the evidence shows.

Cost and maturity: better-auth is active (1.7.31, 18 December 2026, MIT; its team announced joining Vercel in July 2026); `@auth/sveltekit` is in maintenance and calls itself experimental; the Node server, its database and its image are new to build, run and back up.

## 3. Comparison

| | A. Forward-auth hardened | B. FastAPI BFF | C. SPA public client | D. SvelteKit BFF |
|---|---|---|---|---|
| Against RFC 10017 | Neither §6's patterns nor §7.1's: login and cookie are the proxy's, cookie on the parent domain | §7.1's shape (OIDC login, own cookie session), BFF cookie rules | Third pattern, not recommended for personal data | First pattern, in another runtime |
| Processes | One | One | One | Two |
| Static client | Stays | Stays | Stays, gains a token store | Goes |
| Stores | Nothing | Sessions | Nothing | Users and sessions, in its own DB |
| Session cookie | Authelia's, `Domain=liesdonk.nl`, Lax | App's, `__Host-`, host-wide | None | Node's |
| Lifetime | Authelia's (defaults 5 min idle, 1 h; remember-me a month) | App's choice | Refresh token, 90 min default | App's choice |
| Expiry seen by client | 401 if `Accept` is JSON (Authelia source) | App's 401 | API's 401, then refresh | App's 401 |
| SSE | Cookie; checked at open only | Cookie; app can end it | No header; workaround | Cookie through Node |
| Non-browser clients | Authelia `Basic` or bearer-authz at the proxy | App validates Authelia tokens | Same as browser | Better-auth tokens or API keys |
| Home screen after expiry | Portal in in-app browser `[unverified]` | Same, but rarer | Same, but rarer | Same, but rarer |

## 4. What must be decided now, and what can wait

Decide before Capture at the table is refined (#3), because the first write fixes it:

1. **The identity the data keys on.** The spec's roster member has one "login username" field. Under A that is a username; under B, C or D it would be Authelia's `sub`, which Authelia names as the only stable link and which is a different value. Keeping authorship on roster-member ids (as the spec already does) and moving the login side into its own record of `(kind or issuer, subject)` per roster member makes a later switch a re-mapping, not a migration. A changed `sub` after an Authelia database loss is then the same re-mapping. This changes spec section 5's roster member.
2. **A CSRF defence for writes.** Needed in A, B and D alike: a required custom header on unsafe methods, `Sec-Fetch-Site` checked when present, no CORS. It goes into the threat model with the first write.
3. **The client's expiry contract.** 401 (and `opaqueredirect`) means login expired; `TypeError` means unreachable; the client sends `Accept: application/json`. True for every option, and `login.md` already reserves 401 for it.

Decide before Live between devices is refined (#5):

4. **SSE over WebSocket, authenticated by the same-origin cookie**, with the server closing each stream after a bounded time under A, or when the session ends under B. Works in A, B and D; only C forces a different transport.

Decide now, because it sets the shape of items 1 to 3 and of the next two milestones:

5. **Whether the app does its own login (B) or keeps the proxy's (A).** Answering it with B changes `stated` items (section 6), so it is the owner's call; but the identity of item 1 and the first stored author follow from it, and switching after Capture at the table means re-mapping every roster member and changing the deployment under people's phones. If B, it is built at the start of Capture at the table, before the first write; Running at home stays as it is.

Can wait, with a named trigger:

6. **How #266's clients log in.** Under A, Authelia's bearer-authz at the proxy, if it passes the person's name (`[unverified]`); under B, the app as resource server with introspection. Waits for #266.
7. **Under A, a later move to B.** Triggers: the home-screen check on #246 fails after expiry; Authelia's lifetimes prove too short at the table; #266 needs tokens the proxy cannot check.

Not recommended at all: C (against current practice for this kind of data, and it breaks `EventSource`) and D (a second runtime for no gain over B).

## 5. Recommendation (proposal)

Move to B: FastAPI as the backend-for-frontend, logging people in with OpenID Connect against Authelia (code flow, PKCE, Authlib in the same process), keeping its own server-side session behind a `__Host-` cookie, and validating Authelia's access tokens by introspection for clients outside a browser. Build it at the start of Capture at the table, before the first write. Decide items 1 to 4 now in B's terms: login identity is `iss` plus `sub`; CSRF by custom header and `Sec-Fetch-Site`; 401 means expired; SSE over the session cookie.

Reasons, from the evidence rather than from today's design:

- B is the shape current practice gives for a same-domain app (RFC 10017 §7.1, with §6.1.3.2's cookie rules). A is not: its login and cookie are the proxy's, and the cookie is on the parent domain with `SameSite=Lax`, which RFC 10017 and OWASP both advise against. A can be hardened, but not to that standard, because the cookie is not the app's.
- B puts the session's lifetime and its end under the app's control. That answers two of Live between devices' problems directly: the app can end a stream when the session ends, and a reading-only device is not logged out by Authelia's inactivity timer.
- B gives #266 its separate API login on the same footing (Authelia's device flow or client credentials, checked by introspection), which is what the owner asked for there.
- B keeps one process, one image and the static client; its pieces are maintained (Authlib, Authelia 4.39's provider). C and D cost more and give less.
- The identity the data keys on is hard to change later; B fixes it once as `iss` plus `sub`, Authelia's only supported account link, before anything is stored.

What B does not fix: the home-screen question. B's login also goes through Authelia's portal on another host, so it only makes it rarer (a longer app session) and lets the app open it with `window.open`, which Apple advises for OAuth in home-screen apps. #246 still has to test it.

The case for A, if the owner keeps the login at the proxy: it costs a few dozen lines, changes nothing in the deployment, and its gaps (expiry, CSRF, streams) have cheap answers. It is short of current practice in the cookie it cannot control, not unsafe for six people behind the owner's own login. If A is chosen, item 1 should still store the login identity in its own record, so that a later B is a re-mapping, not a migration.

This verdict reverses the earlier, rejected pass, which kept forward-auth. What moved it is the text of RFC 10017 §7.1 (an app's own OIDC login and session, not a proxy's) and Authelia's own source on inactivity and on `sub`, not the starting point.

## 6. Where the evidence meets `stated` items

- **Spec "OIDC login inside the app"**, out of scope for the first version, and section 10's `header` default: B brings the first forward and replaces the second. The owner corrected this paper's first reading on 18 December: it "was never a non-goal. It was a nice-to-have not a must". The spec's only stated reason for OIDC (home-screen redirects) is not what the evidence supports; the reasons are the cookie, the session's lifetime, and #266.
- **Spec section 10**: "A likely reason to add [OIDC]: mobile home-screen web apps handle forward-auth login redirects badly." An OIDC login in the app also sends the phone to Authelia's portal on another host, so OIDC alone does not fix that. What it adds is an app-controlled session lifetime and control over how the login opens. The in-app browser's cookie question remains, and only #246 on an iPhone answers it.
- **Spec goal 5**, "self-hosted behind the owner's existing Traefik reverse proxy and forward-auth": B keeps the proxy but takes forward-auth off the app's route.
- **Running at home's "this milestone stores nothing"**: B, built in Capture at the table, leaves it intact; building B earlier would overturn it.
- **#266, "token authenticated or something", after OIDC**: B is that order. Under A, Authelia's bearer-authz at the proxy may offer a path with no OIDC in the app, if it passes the name.
- **Spec section 5, roster member's "login username"**: item 1 proposes a login identity record instead; the spec is provisional, but the change should be the owner's.
- **Decision 0003, one process**: no option but D overturns it.

## 7. Open points that matter

- `[unverified]` Whether the cookie set in iOS's in-app browser during an Authelia login returns to the home-screen web app. Settled by #246 on an iPhone, after the login expires.
- `[unverified]` Whether a proxy-checked SSE stream outlives a logout. Settled by holding a stream open past a logout on the deployment.
- `[unverified]` Whether Authelia's `expiration` slides with each request (the source suggests it does), which decides how long a device in use stays logged in.
- `[unverified]` Whether Authelia's forward-auth can pass the user's `sub`, which bears on item 1 under A.
- `[unverified]` `EventSource`'s `Accept` in Firefox and Safari; the `/api/me` probe on `error` makes A safe either way.
- `[unverified]` For B, whether `SameSite=Strict` survives the return from a same-site portal.
