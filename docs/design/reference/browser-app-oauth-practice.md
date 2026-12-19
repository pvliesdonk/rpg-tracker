---
type: Reference
title: "Authenticating a browser application's calls to its own API: current best practice"
description: What the IETF, W3C, WHATWG and OWASP say about authenticating a browser application to its API — OAuth browser architectures, session cookies, CSRF, token storage and transport.
subject_version: "RFC 10017 (BCP 212, August 2026); RFC 9700 (BCP 240); draft-ietf-oauth-v2-1-18; draft-ietf-httpbis-rfc6265bis-22; draft-ietf-httpbis-layered-cookies-02; Fetch Metadata WD 2026-09-21; OWASP Cheat Sheet Series at ad0e0e6"
valid_for: "until 2027-06-18; re-check sooner if OAuth 2.1, RFC 6265bis or the __Http- cookie prefixes are published"
generated:
  by: process:researching-references
  at: 2026-12-18T22:00:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T23:15:00+00:00
  - by: process:researching-references
    at: 2026-12-19T12:00:00+00:00
status: stable
sources:
  - id: rfc10017
    title: "RFC 10017 (BCP 212), OAuth 2.0 for Browser-Based Applications, August 2026"
    resource: https://www.rfc-editor.org/rfc/rfc10017.txt
    accessed: 2026-12-18
  - id: rfc9700
    title: "RFC 9700 (BCP 240), Best Current Practice for OAuth 2.0 Security, January 2025"
    resource: https://www.rfc-editor.org/rfc/rfc9700.txt
    accessed: 2026-12-18
  - id: oauth21
    title: "draft-ietf-oauth-v2-1-18, The OAuth 2.1 Authorization Framework, 11 December 2026"
    resource: https://www.ietf.org/archive/id/draft-ietf-oauth-v2-1-18.txt
    accessed: 2026-12-18
  - id: rfc6265bis
    title: "draft-ietf-httpbis-rfc6265bis-22, Cookies, 1 December 2025"
    resource: https://www.ietf.org/archive/id/draft-ietf-httpbis-rfc6265bis-22.txt
    accessed: 2026-12-18
  - id: layered-cookies
    title: "draft-ietf-httpbis-layered-cookies-02, Cookies, 21 May 2026"
    resource: https://www.ietf.org/archive/id/draft-ietf-httpbis-layered-cookies-02.txt
    accessed: 2026-12-18
  - id: datatracker
    title: IETF Datatracker records for the browser-apps, 6265bis and layered-cookies drafts
    resource: https://datatracker.ietf.org/doc/draft-ietf-httpbis-rfc6265bis/
    accessed: 2026-12-18
  - id: html-sites
    title: WHATWG HTML, 7.1.1.1 Sites
    resource: https://html.spec.whatwg.org/multipage/browsers.html#sites
    accessed: 2026-12-18
  - id: fetch-metadata
    title: "Fetch Metadata Request Headers, W3C Working Draft, 21 September 2026"
    resource: https://w3c.github.io/webappsec-fetch-metadata/
    accessed: 2026-12-19
  - id: rfc6750
    title: "RFC 6750, The OAuth 2.0 Authorization Framework: Bearer Token Usage"
    resource: https://www.rfc-editor.org/rfc/rfc6750.txt
    accessed: 2026-12-18
  - id: rfc9449
    title: "RFC 9449, OAuth 2.0 Demonstrating Proof of Possession (DPoP)"
    resource: https://www.rfc-editor.org/rfc/rfc9449.txt
    accessed: 2026-12-18
  - id: owasp-session
    title: OWASP Session Management Cheat Sheet (commit ad0e0e6)
    resource: https://github.com/OWASP/CheatSheetSeries/blob/ad0e0e691f66a6cfb85f6146ce51174e770ceefc/cheatsheets/Session_Management_Cheat_Sheet.md
    accessed: 2026-12-18
  - id: owasp-csrf
    title: "OWASP Cross-Site Request Forgery Prevention Cheat Sheet (commit ad0e0e6)"
    resource: https://github.com/OWASP/CheatSheetSeries/blob/ad0e0e691f66a6cfb85f6146ce51174e770ceefc/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.md
    accessed: 2026-12-18
  - id: owasp-html5
    title: "OWASP HTML5 Security Cheat Sheet (commit ad0e0e6)"
    resource: https://github.com/OWASP/CheatSheetSeries/blob/ad0e0e691f66a6cfb85f6146ce51174e770ceefc/cheatsheets/HTML5_Security_Cheat_Sheet.md
    accessed: 2026-12-18
  - id: owasp-jwt
    title: "OWASP JSON Web Token Cheat Sheet (commit ad0e0e6)"
    resource: https://github.com/OWASP/CheatSheetSeries/blob/ad0e0e691f66a6cfb85f6146ce51174e770ceefc/cheatsheets/JSON_Web_Token_Cheat_Sheet.md
    accessed: 2026-12-18
  - id: owasp-websocket
    title: "OWASP WebSocket Security Cheat Sheet (commit ad0e0e6)"
    resource: https://github.com/OWASP/CheatSheetSeries/blob/ad0e0e691f66a6cfb85f6146ce51174e770ceefc/cheatsheets/WebSocket_Security_Cheat_Sheet.md
    accessed: 2026-12-18
  - id: html-sse
    title: WHATWG HTML, 9.2.2 The EventSource interface
    resource: https://html.spec.whatwg.org/multipage/server-sent-events.html#the-eventsource-interface
    accessed: 2026-12-18
  - id: whatwg-websockets
    title: "WHATWG WebSockets Standard, 3.1 Interface definition"
    resource: https://websockets.spec.whatwg.org/#interface-definition
    accessed: 2026-12-18
  - id: chromestatus-http-prefix
    title: Chrome Platform Status, Http cookie prefix
    resource: https://chromestatus.com/feature/5170139586363392
    accessed: 2026-12-18
  - id: mozilla-1982555
    title: Mozilla bug 1982555 (rename __HostHttp- to __Host-Http-)
    resource: https://bugzilla.mozilla.org/show_bug.cgi?id=1982555
    accessed: 2026-12-18
---

# Authenticating a browser application's calls to its own API: current best practice

What the standards bodies and OWASP say, as of December 2026, about how a
browser application authenticates its requests to its own API. It records the
world, not this project's choice. Markers name the document; section numbers
are in the prose.

## Scope

- Covers: the sources listed in the frontmatter, as far as browser
  authentication to an API goes.
- Does not cover: OpenID Connect Core itself, authorization-server
  configuration, forward-auth proxies (see
  [traefik-forward-auth.md](traefik-forward-auth.md)), CSP.
- Depended on by: the options analysis for #267 (how the browser client
  authenticates to the API).

## Claims

### Document status

- "OAuth 2.0 for Browser-Based Applications" is published as RFC 10017,
  category Best Current Practice, BCP 212, dated August 2026.
  [source: rfc10017]
- Datatracker lists it as the RFC of draft-ietf-oauth-browser-based-apps,
  whose last revision is -27. [source: datatracker]
- RFC 9700 is BCP 240, January 2025, and updates RFC 6749, 6750 and 6819.
  [source: rfc9700]
- The latest OAuth 2.1 draft is draft-ietf-oauth-v2-1-18, 11 December 2026,
  expiring 14 June 2027; it is still an Internet-Draft. [source: oauth21]
- The latest RFC 6265bis revision is -22 (1 December 2025); datatracker
  gives its IESG state as "RFC Ed Queue", so it is approved but not yet an
  RFC. [source: datatracker]
- draft-ietf-httpbis-layered-cookies-02 (21 May 2026) says it obsoletes
  RFC 6265 and 6265bis, and it defines the `__Http-` and `__Host-Http-`
  prefixes. [source: layered-cookies]
- Datatracker marks layered-cookies-02 expired (22 November 2026); RFC 10017
  nonetheless cites it for `__Host-Http-`. [source: datatracker]
  [source: rfc10017]

### The three architectures (RFC 10017)

- §6 names three patterns, "presented in decreasing order of security":
  backend-for-frontend (BFF), token-mediating backend, and browser-based
  OAuth client. [source: rfc10017]
- BFF (§6.1): a server-side component is a confidential OAuth client, keeps
  access and refresh tokens in a cookie-based session, and forwards every API
  request with the access token attached; no token reaches the browser.
  [source: rfc10017]
- In a BFF the BFF MUST be a confidential client and MUST use the
  authorization code grant (§6.1.3.1). [source: rfc10017]
- A BFF may host an internal resource server itself; "authorization from the
  point of view of the resource server does not change, as the user's session
  is internally translated to the access token and its claims" (§6.1.2.5).
  [source: rfc10017]
- Server-side BFF sessions are "only recommended in small-scale scenarios"
  (scaling cost); client-side signed sessions work in a BFF because
  revocation follows the tokens (§6.1.2.3). [source: rfc10017]
- The BFF is "strongly recommended for business applications, sensitive
  applications, and applications that handle personal data" (§6.1.4.3).
  [source: rfc10017]
- Token-mediating backend (§6.2): the backend is the confidential client and
  hands the access token (never the refresh token) to the browser, which calls
  the resource server directly; consider it only when a full BFF is not
  viable (§6.2.4.4). [source: rfc10017]
- Browser-based OAuth client (§6.3): a public client in the browser obtains
  and stores access and refresh tokens itself; it is "not recommended for
  business applications, sensitive applications, and applications that handle
  personal data" (§6.3.4.3). [source: rfc10017]
- §7.1 ("Single-Domain Browser-Based Applications (Not Using OAuth)") says
  OAuth between a frontend and its own backend "is often not needed": the
  application can use OpenID Connect for login and then a server-side
  cookie-based session, protected as in §6.1.3.2. [source: rfc10017]
- §7.1 still lists advantages of OAuth on a common domain (future domains,
  library support, central login and MFA, split of authentication from
  resource serving), and §1 puts the OIDC-then-own-session scenario out of
  the document's scope. [source: rfc10017]
- Under §7.1.1 the cookie-session pattern is exposed only to proxying
  requests through the browser, with client hijacking as consequence.
  [source: rfc10017]

### What script in the page can do (RFC 10017 §5)

- Malicious JavaScript "has the same privileges as the legitimate
  application code" (§5). [source: rfc10017]
- §5.1 names four scenarios: single-execution token theft, persistent token
  theft (stealing the latest tokens on a timer), acquisition and extraction
  of new tokens (a silent authorization-code flow in a hidden iframe), and
  proxying requests via the user's browser. [source: rfc10017]
- Persistent theft defeats short lifetimes and refresh-token rotation: the
  attacker can keep the application from using the latest refresh token, so
  reuse is never detected (§5.1.2). [source: rfc10017]
- Against acquisition of new tokens "there are no practical security
  mechanisms for frontend applications"; DPoP does not help because the
  attacker binds the new tokens to their own key (§5.1.3). [source: rfc10017]
- Proxying requests through the browser "also occurs with server-side web
  applications using HttpOnly session cookies" and "cannot be stopped or
  prevented by application-level security measures" (§5.1.4). [source: rfc10017]
- Client hijacking is "inherent to the nature of browser-based
  applications"; only stopping malicious code from running prevents it
  (§6.1.4.1). [source: rfc10017]
- Per architecture: a BFF leaves only proxying (§6.1.4); a token-mediating
  backend adds theft of access tokens (§6.2.4.1); a browser-based client is
  exposed to all four scenarios and to theft of refresh tokens (§6.3.4.1).
  [source: rfc10017]
- HttpOnly cookies keep the session state out of the attacker's reach, which
  "prevents the escalation from client hijacking to session hijacking"
  (§6.1). [source: rfc10017]

### Session cookies (RFC 10017, OWASP)

- RFC 10017 §6.1.3.2 for BFF cookies: Secure MUST, HttpOnly MUST,
  SameSite=Strict SHOULD, Path `/` SHOULD, no Domain attribute SHOULD, and
  a name prefix showing it was set over HTTP SHOULD, "for example, by using
  the __Host-Http- prefix" cited to layered-cookies-02. [source: rfc10017]
- The same section says the SHOULD items are not MUST only so that existing
  architectures can comply, and deviating "requires proper motivation".
  [source: rfc10017]
- A client-side session cookie that contains access tokens SHOULD be
  encrypted (§6.1.3.2). [source: rfc10017]
- OWASP: Secure is "mandatory" and HttpOnly is "mandatory" for session-ID
  cookies; HttpOnly protects only the cookie's confidentiality, not against
  XSS-driven requests. [source: owasp-session]
- OWASP: session cookies "must explicitly set SameSite=Strict (preferred) or
  SameSite=Lax", treated as defence in depth against CSRF, not a
  replacement for a token. [source: owasp-session]
- OWASP recommends `__Host-` for session IDs, with the example attribute set
  `Secure; HttpOnly; SameSite=Strict; Path=/`. [source: owasp-session]
- The same OWASP sheet also says Domain should not be set and Path "should be
  set as restrictive as possible to the web application path"; it adds that
  Path does not isolate applications on one host and advises against running
  several applications on the same host. [source: owasp-session]
- OWASP: session IDs need at least 64 bits of entropy from a CSPRNG; if you
  generate your own, use at least 128 bits; the value must be meaningless.
  [source: owasp-session]
- OWASP: the session ID must be renewed after any privilege change, and
  regeneration at login is "mandatory" against session fixation.
  [source: owasp-session]
- OWASP: every session should have an idle timeout and an absolute timeout,
  enforced server-side; a renewal timeout is optional; the sheet quotes
  NIST SP 800-63B-4 upper bounds (AAL2: 24 h overall, 1 h inactivity).
  [source: owasp-session]
- OWASP: do not store authentication tokens, session IDs, JWTs or refresh
  tokens in localStorage or sessionStorage; prefer HttpOnly Secure
  SameSite=Strict cookies or a BFF. [source: owasp-session]
- OWASP JWT: for user sessions, JWTs need a deny list for invalidation, which
  removes the statelessness; consider "a plain session system" instead.
  [source: owasp-jwt]

### Cookie mechanics (6265bis-22, layered-cookies-02, HTML)

- `__Host-` (6265bis §4.1.3.2): the cookie must have Secure, a Path
  attribute with value `/`, and no Domain attribute; ports are the only part
  of the origin it ignores. [source: rfc6265bis]
- The user agent ignores a `__Host-` cookie unless secure-only, host-only,
  and the attribute list contains Path with value `/` (§5.7, step 21); the
  name match there is case-insensitive. [source: rfc6265bis]
- Therefore a `__Host-` cookie cannot be scoped to a path prefix such as
  `/tracker`: it must be `Path=/` and is sent to every path on the host.
  [source: rfc6265bis]
- `__Secure-` requires only the Secure attribute (6265bis §4.1.3.1); OWASP
  adds that it may carry Domain, any Path, and be overwritten by
  subdomains. [source: rfc6265bis] [source: owasp-csrf]
- `__Http-` requires Secure and HttpOnly; `__Host-Http-` requires Secure,
  HttpOnly, Path `/` and no Domain (layered-cookies §4.1.3.3–4.1.3.4); they
  are not in 6265bis-22. [source: layered-cookies]
- In layered-cookies the store algorithm rejects a `__host-http-` cookie that
  is not both Host- and Http-prefix compatible (§5.4.3, step 16). A
  `__Host-Http-` name also begins with `__Host-`, so a browser that only
  implements 6265bis still enforces the `__Host-` rules on it (6265bis §5.7
  step 21). [source: layered-cookies] [source: rfc6265bis]
- Chrome Platform Status lists the Http cookie prefix with desktop
  milestone 140, status text "Proposed", and its summary still spells it
  `__HostHttp`; Firefox and Safari positions are "Positive" and "Support".
  [source: chromestatus-http-prefix]
- Mozilla bug 1982555, "Rename the __HostHttp- cookie prefix to
  __Host-Http-", is resolved fixed for the 144 branch. [source: mozilla-1982555]
- Which browsers enforce `__Http-` and `__Host-Http-` today is [unverified]:
  settle it from each engine's release notes or a web-platform-tests run.
- Without Domain, the cookie goes only to the origin server; with
  `Domain=site.example` it goes to site.example and every subdomain
  (§4.1.2.3). [source: rfc6265bis]
- A host may set a cookie for any parent domain that includes it:
  foo.site.example can set `Domain=site.example`, and bar.site.example
  cannot tell it from its own cookie (§4.1.2.3, §8.6 "Weak Integrity").
  [source: rfc6265bis]
- Path gives no integrity: any response on a host can set any Path, so
  servers SHOULD NOT run mutually distrusting services on different paths of
  the same host and use cookies for security-sensitive data (§8.6); some
  user agents expose cookies across paths through `document.cookie`, and
  cookies ignore ports (§8.5). [source: rfc6265bis]
- Strict: the cookie is sent only with same-site requests, so not even on a
  cross-site top-level navigation. Lax: same-site requests plus cross-site
  top-level navigations with a safe method (§4.1.2.7, §5.6.7.1). An unknown
  value is enforced like Lax. [source: rfc6265bis]
- SameSite=Strict is "a robust defense against CSRF" but should not be the
  whole defence; server-side defences (CSRF tokens, idempotent safe methods)
  are "strongly encouraged" (§8.8.1). [source: rfc6265bis]
- "Same site" is defined by HTML: two origins are same site when scheme and
  registrable domain match (port ignored), so https://a.example.com and
  https://b.example.com are same site. [source: html-sites]
- RFC 10017 §6.1.3.3.1 draws the consequence: SameSite falls short when the
  BFF shares a site with other applications; a subdomain takeover of a
  sibling enables CSRF against the BFF. [source: rfc10017]

### CSRF defences

- A BFF MUST implement a CSRF defence (RFC 10017 §6.1.3.3). [source: rfc10017]
- CORS can serve as that defence, but CORS-safelisted requests (GET,
  form POST, a bodiless POST) skip the preflight; so the BFF SHOULD require a
  custom request header and, when it does, MUST check it on every request
  (§6.1.3.3.2). [source: rfc10017]
  [pins: tests/api/test_forgery.py::test_an_unsafe_request_without_the_header_is_refused]
- Serving the frontend from the BFF's own origin means the custom header
  costs no preflight (§6.1.3.3.2). [source: rfc10017]
- A framework's built-in double-submit cookie is acceptable as a low-effort
  alternative, "not necessarily recommended over the CORS approach"
  (§6.1.3.3.3). [source: rfc10017]
- OWASP: "XSS can defeat all CSRF mitigation techniques". [source: owasp-csrf]
- OWASP's order: use the framework's built-in protection; otherwise CSRF
  tokens on all state-changing requests (synchronizer token when stateful,
  signed double-submit when stateless, bound to the session); Fetch Metadata
  with an origin-check fallback for modern-browser-only software; custom
  request headers for API-driven sites; no state change on GET.
  [source: owasp-csrf]
- OWASP: the custom-header defence works because requests with custom
  headers are preflighted; allowing CORS from all subdomains by pattern lets
  a taken-over subdomain forge the header. [source: owasp-csrf]
- OWASP Fetch Metadata policy: reject unsafe methods with
  `Sec-Fetch-Site: cross-site`; allow `same-origin`; "treat same-site as
  allowed only if your threat model trusts sibling subdomains"; fall back to
  Origin/Referer checks when the headers are absent (that fallback is "a
  mandatory requirement"). [source: owasp-csrf]
  The notebook departs from the fallback: it refuses `same-site` and `none`
  too, and a request without Fetch Metadata is held by the custom header
  rather than by Origin ([Login](../login.md), Forged requests).
  [pins: tests/api/test_forgery.py::test_an_unsafe_request_from_anywhere_else_is_refused_even_with_the_header]
- OWASP: SameSite is defence in depth; it is "scoped to the registrable
  domain, not the origin", so sibling hosts can issue same-site requests.
  SameSite alone suffices only under listed conditions, the first being that
  no host on the registrable domain is outside your control. [source: owasp-csrf]
- OWASP Origin check: compare the Origin (else Referer) with the target
  origin; never allowlist `Origin: null`; behind a proxy, configure the
  target origin or trust X-Forwarded-Host only from trusted proxies.
  [source: owasp-csrf]
- OWASP WebSocket: browsers send cookies on the handshake, so validate the
  Origin header on every handshake against an allowlist (cross-site WebSocket
  hijacking). [source: owasp-websocket]

### Fetch Metadata

- `Sec-Fetch-Site` takes `cross-site`, `same-origin`, `same-site` or `none`;
  `none` marks user-initiated navigations such as typed URLs (§2.3).
  [source: fetch-metadata]
- The value is computed over the request's whole URL list: any cross-site
  hop makes it `cross-site`, even if the chain returns to the origin
  (§2.3, §4.1). [source: fetch-metadata]
- The header is set only for potentially trustworthy URLs (the algorithm
  asserts it, §2.3). [source: fetch-metadata]
- `same-site` covers a different subdomain of the same registrable domain
  (the §4.1 example: example.com to subdomain.example.com). [source: fetch-metadata]
- `Sec-Fetch-Mode` carries the request's mode; its values include `cors`,
  `navigate`, `no-cors`, `same-origin` and `websocket` (§2.2). The spec's
  example of a click on a link shows `Sec-Fetch-Mode: navigate` with
  `Sec-Fetch-Dest: document`, and an image shows `no-cors` (§1.1).
  [source: fetch-metadata] [pins: tests/api/test_login.py::test_with_a_login_url_only_a_page_navigation_is_sent_to_log_in]
- Which mode a script or a `fetch()` call gets is defined in the Fetch
  Standard's request modes, not read on 19 December 2026. [unverified]: the
  notebook redirects only on `navigate`, so any other mode is refused, which
  is the safe side; reading Fetch §2.2.5 would settle it.
- The headers are appended in Fetch's HTTP-network-or-cache fetch and only
  when the URL is potentially trustworthy (§3), so a request over plain
  `http` to a non-local host carries none. [source: fetch-metadata]

### Tokens in the browser (RFC 10017 §8, OWASP)

- Storing a token in a script-written cookie is NOT RECOMMENDED, because the
  browser then sends it on every request to that domain (§8.1).
  [source: rfc10017]
- Service worker or web worker storage isolates existing tokens, but the
  attacker can still obtain new ones; IndexedDB is shared with the page, so
  a service worker has no isolated persistent storage (§8.2, §8.3).
  [source: rfc10017]
- A web worker can hold the refresh token while the page gets only the
  access token; the access token stays exposed (§8.3). [source: rfc10017]
- In-memory storage does not persist across page loads; closures can be
  undermined by prototype poisoning (§8.4). [source: rfc10017]
- localStorage is readable by any same-origin script; sessionStorage is per
  tab; IndexedDB is shared across tabs and service workers; none can "fully
  mitigate token exfiltration" (§8.5). [source: rfc10017]
- No browser storage is guaranteed to be encrypted at rest, and a
  non-exportable WebCrypto key is not guaranteed to be protected on disk
  (§8.6). [source: rfc10017]
- OWASP HTML5: do not store session identifiers in local storage; since
  storage cannot be scoped to a path, avoid hosting several applications on
  one origin. [source: owasp-html5]
- RFC 10017 §9.4 calls one application per origin "a best practice".
  [source: rfc10017]

### OAuth rules that apply to any browser client

- Public clients MUST use PKCE; confidential clients are RECOMMENDED to;
  S256 is the only method that does not expose the verifier (RFC 9700
  §2.1.1). [source: rfc9700]
- RFC 10017 §6.3.2.1 makes PKCE a MUST for browser public clients and
  requires authorization servers to enforce it. [source: rfc10017]
- OAuth 2.1 -18 requires PKCE of all clients, with one exception: a
  confidential client the server trusts to implement the OIDC nonce
  correctly (§4.1.1, §7.5.1.1); it removes the `plain` method (§10).
  [source: oauth21]
- Redirect URIs: exact string matching, except localhost ports for native
  apps (RFC 9700 §2.1). [source: rfc9700]
- Implicit grant: SHOULD NOT (RFC 9700 §2.1.2); for browser clients MUST NOT
  (RFC 10017 §7.2); omitted from OAuth 2.1 (§10.1). [source: rfc9700]
  [source: rfc10017] [source: oauth21]
- Resource owner password credentials grant: MUST NOT be used (RFC 9700
  §2.4, RFC 10017 §7.3); omitted from OAuth 2.1 (§10). [source: rfc9700]
  [source: rfc10017] [source: oauth21]
- Public-client refresh tokens MUST be sender-constrained or rotated
  (RFC 9700 §2.2.2, §4.14.2; OAuth 2.1 §4.3.1). [source: rfc9700]
  [source: oauth21]
- For browser clients the authorization server additionally MUST cap refresh
  token lifetime (or idle expiry), MUST NOT extend a pre-established
  expiration on rotation, and SHOULD tie it to the user's session at the
  server (RFC 10017 §6.3.2.3).
  [source: rfc10017]
- Access tokens SHOULD be audience-restricted to one resource server (or a
  small set), and the resource server MUST refuse a token not meant for it
  (RFC 9700 §2.3). [source: rfc9700]
- OWASP JWT: a verifier must check its own identifier in `aud`, check `iss`,
  and select keys only from the validated issuer's key set. [source: owasp-jwt]

### Bearer token transport (RFC 6750, OAuth 2.1, browser APIs)

- RFC 6750 §2 offers three ways: the Authorization header (SHOULD; resource
  servers MUST support it), a form-encoded body (only under conditions,
  never with GET), and a URI query parameter. [source: rfc6750]
- The query-parameter method SHOULD NOT be used unless the header and body
  are impossible, because the URL is likely to be logged (§2.3); tokens
  SHOULD NOT be passed in page URLs (§5.3). [source: rfc6750]
- OAuth 2.1 -18: clients MUST NOT send the access token in a query
  parameter, and resource servers MUST ignore one there (§5.1); bearer tokens
  MUST NOT be passed in page URLs (§7.1.3.7). [source: oauth21]
- The `EventSource` constructor takes a URL and an init dictionary whose
  only member is `withCredentials`. [source: html-sse]
- The `WebSocket` constructor takes only a URL and subprotocols.
  [source: whatwg-websockets]
- OWASP WebSocket: send the token in the first message over WSS rather than
  in the URL. [source: owasp-websocket]

### Sender-constrained tokens (DPoP)

- DPoP binds a token to a public key at issuance; the client proves
  possession of the private key on each use (RFC 9449 §2). [source: rfc9449]
- With a non-extractable WebCrypto key, exfiltrated tokens alone are
  unusable, but XSS can still make proofs through the page, which DPoP
  treats as out of scope (RFC 9449 §2). [source: rfc9449]
- RFC 10017: a browser client can keep a non-extractable key pair in
  IndexedDB, which stops token exfiltration, but not acquisition of new
  tokens bound to the attacker's own key (§6.3.4.2.2, §9.2). [source: rfc10017]
- In a token-mediating backend, DPoP would split responsibilities across two
  parties and is out of scope (§6.2.4.3.2). [source: rfc10017]

### Who each approach suits, as the sources say

- RFC 10017 places it: a common-domain frontend and API may need no OAuth
  between them (§7.1); a BFF for business, sensitive and personal-data
  applications (§6.1.4.3); a browser-based client not for those (§6.3.4.3).
  OWASP JWT points session use at "a plain session system". [source: rfc10017]
  [source: owasp-jwt]

## Where this project departs from the subject

Not decided here; see the options analysis for #267.

## Not covered

- Browser enforcement of `__Http-` and `__Host-Http-` [unverified]; see
  above for what would settle it.
- Whether an RFC number has been assigned to 6265bis since 2026-12-15
  [unverified]: check the RFC Editor queue.
- OpenID Connect Core requirements (nonce, ID token validation) and
  authorization-server session management: not read for this page.
