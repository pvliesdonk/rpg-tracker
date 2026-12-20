---
type: Reference
title: "Authentication building blocks for a FastAPI server: fastapi.security, Starlette sessions, Authlib and others"
description: What fastapi.security's classes do and do not do at request time, how Starlette's SessionMiddleware stores and scopes its cookie, how Authlib's Starlette OAuth client runs an OIDC code flow, what PyJWT, joserfc and token introspection offer a resource server, which FastAPI auth packages are maintained, and how a WebSocket handshake carries credentials.
subject_version: "FastAPI 0.168.1, Starlette 1.10.0, Authlib 1.9.12, joserfc 1.8.0, PyJWT 2.15.1, itsdangerous 2.2.0, uvicorn 0.56.0"
valid_for: "FastAPI 0.168.x, Starlette 1.x, Authlib 1.9.x"
generated:
  by: process:researching-references
  at: 2026-12-18T22:00:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T23:00:00+00:00
  - by: process:researching-references
    at: 2026-12-19T12:00:00+00:00
status: stable
sources:
  - id: fa-security
    title: FastAPI 0.168.1 source, fastapi/security/ (oauth2.py, http.py, api_key.py, open_id_connect_url.py, utils.py)
    resource: https://github.com/fastapi/fastapi/tree/0.168.1/fastapi/security
    accessed: 2026-12-18
  - id: fa-compare
    title: FastAPI compare 0.168.0...0.168.1 (files changed)
    resource: https://github.com/fastapi/fastapi/compare/0.168.0...0.168.1
    accessed: 2026-12-18
  - id: fa-deps
    title: FastAPI 0.168.1 source, fastapi/dependencies/utils.py (special parameter types)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/dependencies/utils.py
    accessed: 2026-12-18
  - id: fa-ws-doc
    title: FastAPI 0.168.1 docs, Advanced User Guide, WebSockets (docs/en/docs/advanced/websockets.md and docs_src/websockets_/tutorial002.py)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/docs/en/docs/advanced/websockets.md
    accessed: 2026-12-18
  - id: pypi-fastapi
    title: PyPI JSON, fastapi
    resource: https://pypi.org/pypi/fastapi/json
    accessed: 2026-12-18
  - id: st-sessions
    title: Starlette 1.10.0 source, starlette/middleware/sessions.py
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/middleware/sessions.py
    accessed: 2026-12-18
  - id: st-mw-doc
    title: Starlette 1.10.0 docs, docs/middleware.md, SessionMiddleware
    resource: https://github.com/Kludex/starlette/blob/1.10.0/docs/middleware.md
    accessed: 2026-12-18
  - id: st-release-notes
    title: Starlette 1.10.0, docs/release-notes.md
    resource: https://github.com/Kludex/starlette/blob/1.10.0/docs/release-notes.md
    accessed: 2026-12-18
  - id: st-requests
    title: Starlette 1.10.0 source, starlette/requests.py (url_for, base_url) and starlette/datastructures.py (URL from scope)
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/requests.py
    accessed: 2026-12-18
  - id: st-responses
    title: Starlette 1.10.0 source, starlette/responses.py and starlette/_exception_handler.py (WebSocket denial response)
    resource: https://github.com/Kludex/starlette/blob/1.10.0/starlette/responses.py
    accessed: 2026-12-18
  - id: its-src
    title: itsdangerous 2.2.0 source, src/itsdangerous/signer.py and timed.py
    resource: https://github.com/pallets/itsdangerous/tree/2.2.0/src/itsdangerous
    accessed: 2026-12-18
  - id: pypi-itsdangerous
    title: PyPI JSON, itsdangerous
    resource: https://pypi.org/pypi/itsdangerous/json
    accessed: 2026-12-18
  - id: uv-src
    title: uvicorn 0.56.0 source, protocols/http/h11_impl.py and httptools_impl.py (scheme), protocols/websockets/* (extensions), middleware/proxy_headers.py
    resource: https://github.com/Kludex/uvicorn/tree/0.56.0/uvicorn
    accessed: 2026-12-18
  - id: authlib-src
    title: Authlib 1.9.12 sdist, authlib/integrations/starlette_client/, authlib/integrations/base_client/, authlib/oidc/core/claims.py, authlib/oauth2/
    resource: https://github.com/authlib/authlib/tree/v1.9.12/authlib
    accessed: 2026-12-18
  - id: authlib-doc-starlette
    title: Authlib 1.9.12 docs, docs/oauth2/client/web/starlette.rst and fastapi.rst
    resource: https://github.com/authlib/authlib/blob/v1.9.12/docs/oauth2/client/web/starlette.rst
    accessed: 2026-12-18
  - id: authlib-doc-web
    title: Authlib 1.9.12 docs, docs/oauth2/client/web/index.rst (flow, OAuth 2.0 Code Challenge)
    resource: https://github.com/authlib/authlib/blob/v1.9.12/docs/oauth2/client/web/index.rst
    accessed: 2026-12-18
  - id: authlib-readme
    title: Authlib 1.9.12 README.md, License
    resource: https://github.com/authlib/authlib/blob/v1.9.12/README.md
    accessed: 2026-12-18
  - id: pypi-authlib
    title: PyPI JSON, authlib
    resource: https://pypi.org/pypi/authlib/json
    accessed: 2026-12-18
  - id: joserfc-src
    title: joserfc 1.8.0 sdist, src/joserfc/jwt.py, src/joserfc/_rfc7519/claims.py, docs/guide/jwt.rst
    resource: https://github.com/authlib/joserfc/tree/1.8.0
    accessed: 2026-12-18
  - id: pypi-joserfc
    title: PyPI JSON, joserfc
    resource: https://pypi.org/pypi/joserfc/json
    accessed: 2026-12-18
  - id: pyjwt-src
    title: PyJWT 2.15.1 sdist, jwt/api_jwt.py, jwt/api_jws.py, jwt/jwks_client.py
    resource: https://github.com/jpadilla/pyjwt/tree/2.15.1/jwt
    accessed: 2026-12-18
  - id: pypi-pyjwt
    title: PyPI JSON, pyjwt
    resource: https://pypi.org/pypi/pyjwt/json
    accessed: 2026-12-18
  - id: fau-readme
    title: fastapi-users README.md (default branch) and GitHub repository metadata
    resource: https://github.com/fastapi-users/fastapi-users
    accessed: 2026-12-18
  - id: fau-pyproject
    title: fastapi-users pyproject.toml (default branch)
    resource: https://github.com/fastapi-users/fastapi-users/blob/master/pyproject.toml
    accessed: 2026-12-18
  - id: pypi-fastapi-users
    title: PyPI JSON, fastapi-users
    resource: https://pypi.org/pypi/fastapi-users/json
    accessed: 2026-12-18
  - id: pypi-httpx-oauth
    title: PyPI JSON, httpx-oauth
    resource: https://pypi.org/pypi/httpx-oauth/json
    accessed: 2026-12-18
  - id: pypi-fastapi-oidc
    title: PyPI JSON, fastapi-oidc
    resource: https://pypi.org/pypi/fastapi-oidc/json
    accessed: 2026-12-18
  - id: pypi-fastapi-azure-auth
    title: PyPI JSON, fastapi-azure-auth
    resource: https://pypi.org/pypi/fastapi-azure-auth/json
    accessed: 2026-12-18
  - id: pypi-fastapi-keycloak-mw
    title: PyPI JSON, fastapi-keycloak-middleware
    resource: https://pypi.org/pypi/fastapi-keycloak-middleware/json
    accessed: 2026-12-18
  - id: pypi-starlette-oauth2-api
    title: PyPI JSON, starlette-oauth2-api
    resource: https://pypi.org/pypi/starlette-oauth2-api/json
    accessed: 2026-12-18
  - id: pypi-types-authlib
    title: PyPI JSON, types-Authlib
    resource: https://pypi.org/pypi/types-Authlib/json
    accessed: 2026-12-19
  - id: rfc6265
    title: RFC 6265, HTTP State Management Mechanism, §6.1 Limits
    resource: https://www.rfc-editor.org/rfc/rfc6265#section-6.1
    accessed: 2026-12-18
  - id: rfc7662
    title: RFC 7662, OAuth 2.0 Token Introspection, §2.1 and §2.2
    resource: https://www.rfc-editor.org/rfc/rfc7662
    accessed: 2026-12-18
  - id: whatwg-ws
    title: WHATWG WebSockets Standard, the WebSocket interface and §2.2 Opening handshake
    resource: https://websockets.spec.whatwg.org/
    accessed: 2026-12-18
---

# Authentication building blocks for a FastAPI server: fastapi.security, Starlette sessions, Authlib and others

What the Python pieces available to a FastAPI server do when it authenticates
a request itself rather than trusting a proxy: FastAPI's security classes,
Starlette's signed-cookie sessions, Authlib's OAuth/OIDC client, the JWT
libraries a resource server would use, token introspection, and the
maintained FastAPI auth packages as of 2026-12-18. It records the libraries'
behaviour, not this project's choice between them.

## Scope

- Covers: `fastapi.security` at request time and in OpenAPI; Starlette's
  `SessionMiddleware`; Authlib's Starlette client (`OAuth.register`,
  `authorize_redirect`, `authorize_access_token`, PKCE, ID token checks) and
  its resource-server classes; PyJWT and joserfc decoding; RFC 7662
  introspection; credentials on a WebSocket handshake; versions and
  maintenance of the packages named.
- Does not cover: the identity provider's side (Authelia's client
  registration, token formats), CSRF protection for cookie sessions, refresh
  tokens, logout beyond a note, `python-jose`.
- Depended on by: `src/whatshisname/api/oidc.py` and
  `src/whatshisname/api/login_sessions.py` (the notebook's own login, #280), and
  `docs/design/login.md`; it informed the authentication decision of issue
  #267. Related pages: [the ASGI root path](asgi-root-path.md),
  [uvicorn's proxy headers](uvicorn-proxy-headers.md),
  [Traefik's ForwardAuth](traefik-forward-auth.md),
  [Starlette's authentication middleware](starlette-authentication.md).

## Claims

### Versions

- The claims on `fastapi.security` were read in the installed 0.168.0
  source; the 0.168.0...0.168.1 compare changes no file under
  `fastapi/security/`, only release notes, the bundled agent skill and
  `__init__.py`. [source: fa-compare]
- FastAPI's latest release on PyPI is 0.168.3, uploaded 2026-12-17.
  [source: pypi-fastapi]
- Authlib 1.9.12 was uploaded 2026-12-16; 1.10.0b1 to 1.10.0b3 are
  pre-releases, the last uploaded 2026-12-11. [source: pypi-authlib]
- joserfc 1.8.0 was uploaded 2026-11-03, BSD-3-Clause. [source: pypi-joserfc]
- PyJWT 2.15.1 was uploaded 2026-09-28, MIT. [source: pypi-pyjwt]
- itsdangerous 2.2.0 (2024-04-16) is its latest release. [source: pypi-itsdangerous]

### fastapi.security at request time

- `OAuth2PasswordBearer` and `OAuth2AuthorizationCodeBearer` read the
  `Authorization` header, split it at the first space, and return the part
  after `Bearer` (scheme compared case-insensitively); a missing header or
  another scheme raises 401 with `WWW-Authenticate: Bearer`, or returns
  `None` when `auto_error=False`. [source: fa-security]
- Neither class validates the token: any string after `Bearer ` is returned
  as is; there is no signature check, expiry check, audience check or JWKS
  fetch anywhere under `fastapi/security/`. [source: fa-security]
  [observed: FastAPI 0.168.0 app with `Depends(OAuth2PasswordBearer(tokenUrl="token"))`, TestClient GET with `Authorization: Bearer not-a-jwt` returned 200 and the string `not-a-jwt`]
- `OpenIdConnect` returns the whole `Authorization` header value, scheme
  included, and raises 401 only when the header is absent; its own docstring
  calls it "only a stub" that "doesn't use the OpenIDConnect URL". It fetches
  no discovery document. [source: fa-security]
- `HTTPBearer` returns `HTTPAuthorizationCredentials(scheme, credentials)`
  and refuses with 401 a missing header, an empty scheme or credentials, or
  a scheme other than bearer; it does not inspect the credentials.
  [source: fa-security]
- `APIKeyHeader`, `APIKeyCookie` and `APIKeyQuery` return the named
  header, cookie or query value, or raise 401 with `WWW-Authenticate: APIKey`
  when it is missing. [source: fa-security]
- In 0.168.x every class answers a missing credential with 401, not 403.
  [source: fa-security]
  [observed: FastAPI 0.168.0 TestClient GET without a header on an `OAuth2PasswordBearer` route returned 401 with `WWW-Authenticate: Bearer`]
- `SecurityScopes` only carries the scopes collected from the dependency
  chain, as `scopes` and a space-joined `scope_str`; checking them against a
  token is left to the dependency. [source: fa-security] [source: fa-deps]

### fastapi.security in OpenAPI and on WebSockets

- Each class carries an OpenAPI security-scheme model (`OAuth2` flows,
  `HTTPBearer`, `APIKey`, `OpenIdConnect` with `openIdConnectUrl`) that
  FastAPI publishes under `components.securitySchemes`, with a `security`
  requirement on each operation that depends on it. [source: fa-security]
  [observed: FastAPI 0.168.0 `app.openapi()` for an `OAuth2PasswordBearer(tokenUrl="token")` route gave `{"type":"oauth2","flows":{"password":{"scopes":{},"tokenUrl":"token"}}}` and `security: [{"OAuth2PasswordBearer": []}]`]
- Every class's `__call__` takes an `HTTPConnection`, the common base of
  `Request` and `WebSocket`, so it resolves as a dependency of a WebSocket
  route too. [source: fa-security] [source: fa-deps]
- On a WebSocket, the 401 `HTTPException` becomes an HTTP denial response
  to the handshake: Starlette rewrites `http.response.*` messages to
  `websocket.http.response.*` for a WebSocket scope.
  [source: st-responses]
  [observed: FastAPI 0.168.0 TestClient `websocket_connect` to an `HTTPBearer`-guarded route without a header raised `WebSocketDenialResponse` with status 401 and `WWW-Authenticate: Bearer`]
- uvicorn 0.56.0 advertises the `websocket.http.response` extension in all
  three WebSocket implementations (websockets, websockets-sansio, wsproto).
  [source: uv-src]

### Credentials on a WebSocket handshake

- Starlette's `WebSocket`, like `Request`, is an `HTTPConnection`, so the
  handshake's `websocket.headers`, `websocket.cookies` and
  `websocket.query_params` are readable before `accept()`.
  [source: st-requests]
- A browser's `WebSocket` constructor takes only a URL and protocols, so a
  page cannot set an `Authorization` header on the handshake.
  [source: whatwg-ws]
- The handshake request is fetched with credentials mode `include`, so the
  browser sends its cookies for the URL. [source: whatwg-ws]
- FastAPI's WebSocket page says `Depends`, `Security`, `Cookie`, `Header`,
  `Path` and `Query` work in WebSocket endpoints, and its example accepts
  either a `session` cookie or a `token` query parameter, closing with
  `WebSocketException(code=WS_1008_POLICY_VIOLATION)` when both are missing.
  [source: fa-ws-doc]

### Starlette SessionMiddleware

- The whole session dict is stored in the cookie: JSON, base64-encoded,
  signed with `itsdangerous.TimestampSigner(secret_key)`; it is signed, not
  encrypted, and the docs call it "readable but not modifiable".
  [source: st-sessions] [source: st-mw-doc]
- `TimestampSigner` with its defaults signs with HMAC-SHA1 over a key
  derived by `django-concat` with salt `itsdangerous.Signer`, and appends a
  timestamp. [source: its-src]
- Defaults: cookie `session`, `max_age` 14 days (`None` makes a browser
  session cookie), `path="/"`, `same_site="lax"`, `https_only=False` (no
  `Secure` flag), no `Domain`, `HttpOnly` always. [source: st-sessions]
- `Set-Cookie` is sent only when the session was modified, so `max_age`
  counts from the last write, not the last request. [source: st-sessions]
- The middleware checks `max_age` twice: in the cookie's `Max-Age` and on
  read through `unsign(max_age=...)`; a bad or expired signature yields an
  empty session, not an error. [source: st-sessions] [source: its-src]
- The cookie's `Path` is the `path` argument and nothing else; the code
  never reads `scope["root_path"]`. Behind a prefix such as `/tracker` the
  cookie goes out with `path=/` unless the application passes
  `path="/tracker"`. [source: st-sessions]
- That is deliberate since Starlette 0.19.0: "`SessionMiddleware` uses an
  explicit `path=...`, instead of defaulting to the ASGI 'root_path'";
  0.15.0 had used the root path. [source: st-release-notes]
- There is no server-side store, so a session cannot be revoked from the
  server; a copied cookie stays valid until its signed timestamp passes
  `max_age` or the secret key changes. [source: st-sessions]
- Starlette does not check the cookie's size; RFC 6265 asks browsers to
  support at least 4096 bytes per cookie (name, value and attributes).
  [source: st-sessions] [source: rfc6265]
- What a browser does with a larger cookie is not settled here.
  [unverified] A browser test setting a 5 KB cookie would settle it.
- On a WebSocket scope it reads the cookie into `websocket.session`, but it
  only writes `Set-Cookie` on `http.response.start`, so changes made during
  an accepted WebSocket are never persisted. [source: st-sessions]
- Changes to nested values are not tracked; only assignments and the dict
  mutators mark the session modified. [source: st-mw-doc] [source: st-sessions]

### Authlib's Starlette OAuth client

- `authlib.integrations.starlette_client.OAuth().register(name,
  client_id=..., client_secret=..., server_metadata_url=...,
  client_kwargs={...})` creates an async client on httpx2, falling back to
  `httpx` with a deprecation warning. [source: authlib-src]
  [source: authlib-doc-starlette]
- `server_metadata_url` is fetched once, on first use, and cached in memory
  for the life of the client object. [source: authlib-src]
- PKCE is on when `client_kwargs` has `code_challenge_method: "S256"`, the
  only method supported; Authlib generates a 48-character `code_verifier`.
  [source: authlib-doc-web] [source: authlib-src]
- With `openid` in the scope, `authorize_redirect` generates a nonce.
  [source: authlib-src]
- `authorize_redirect` stores `state`, `redirect_uri`, `code_verifier` and
  `nonce` under `_state_<name>_<state>` in `request.session`, so it needs
  `SessionMiddleware`; its FastAPI page adds it "to save temporary code &
  state in session". [source: authlib-src] [source: authlib-doc-starlette]
- The stored data also holds the authorization `url`. Starting a new flow
  does not remove older `_state_<name>_*` entries: `set_state_data` only
  adds one, with an expiry an hour on, and expired entries are removed only
  when a callback clears its own state (`clear_state_data`). So each
  abandoned start adds an entry to the session cookie. [source: authlib-src]
  (`base_client/framework_integration.py`) An earlier version of this page
  said a new flow deleted the older entries; that was wrong.
  [pins: tests/api/test_oidc_login.py::test_abandoned_logins_do_not_pile_up_in_the_cookie]
- The stored flow data therefore travels in the signed, client-readable
  session cookie. An `OAuth(cache=...)` keeps the data server-side and only
  a marker in the session. [source: authlib-src] [source: st-sessions]
- `authorize_access_token` checks `state` against the session (raising
  `MismatchingStateError` when nothing matches), sends `code`,
  `code_verifier` and the stored `redirect_uri` to the token endpoint.
  [source: authlib-src] [source: authlib-doc-web]
- It validates the ID token only when the token response has `id_token`
  and the stored state has a `nonce`; it then puts the claims in
  `token["userinfo"]`. [source: authlib-src]
- ID token validation fetches `jwks_uri` from the metadata (re-fetching once
  on an unknown key id), allows the provider's
  `id_token_signing_alg_values_supported` (default `RS256`), requires
  `iss`, `sub`, `aud`, `exp` and `iat`, checks `iss` against the metadata's
  issuer, the time claims with 120 s leeway by default, the nonce and
  `at_hash`. It decodes with joserfc. [source: authlib-src]
- Passing `claims_options` to `authorize_access_token` replaces the default
  options, dropping the issuer check unless the caller adds it.
  [source: authlib-src]
- It does not compare `aud` with the client id directly: when `aud` is not
  the client id alone, it requires an `azp` equal to the client id.
  [source: authlib-src]
- So, with the default options, an ID token whose `aud` names another
  client but whose `azp` is this client's id passes; and when the discovery
  document has no `issuer`, no issuer check runs at all. An `aud` option
  with `values` makes joserfc require one of them in `aud` (a string, or
  any member of a list). [source: authlib-src] (`base_client/async_openid.py`
  `parse_id_token`) [source: joserfc-src] (`_rfc7519/claims.py`
  `check_value`, `validate_aud`)
  [pins: tests/api/test_oidc_login.py::test_a_wrong_id_token_logs_nobody_in]
  [pins: tests/api/test_oidc_login.py::test_an_id_token_from_the_issuer_discovery_names_instead_of_the_configured_one_is_refused]
- Authlib does not build `redirect_uri` itself: the caller passes it to
  `authorize_redirect`, and the docs' Starlette and FastAPI examples pass
  `request.url_for("<route name>")`. [source: authlib-src]
  [source: authlib-doc-starlette]
- `request.url_for` builds an absolute URL from `scope["scheme"]`, the
  `Host` header (else `scope["server"]`), and the app's `root_path`.
  [source: st-requests]
- uvicorn sets `scope["scheme"]` to `http` on a plain-TCP connection; only
  its proxy-headers middleware rewrites it from `X-Forwarded-Proto`. With
  proxy headers off behind a TLS-terminating proxy, the scheme stays `http`.
  [source: uv-src]
  [observed: Starlette 1.10.0 app called with an ASGI scope of scheme `http`, `root_path` `/tracker`, `Host: notes.example.org` and `X-Forwarded-Proto: https`; `request.url_for("auth")` gave `http://notes.example.org/tracker/auth`]
- A caller can pass any absolute string as `redirect_uri` instead, such as
  one from configuration. [source: authlib-src]
- Whether a given provider rejects the `http` redirect URI depends on its
  client registration. [unverified] Authelia's client-registration docs
  would settle it for Authelia.
- The HTTP client Authlib makes for discovery, the key set, the token
  endpoint and userinfo is built from `client_kwargs`; the httpx2 client
  arguments among them, `transport` included, reach `httpx2.AsyncClient`, so
  a caller can pass a transport of its own, such as an in-memory one.
  [source: authlib-src] (`base_client/sync_app.py` `_get_session`,
  `_get_oauth_client`; `httpx_client/utils.py` `HTTPX_CLIENT_KWARGS`)
  [pins: tests/api/test_oidc_login.py::test_a_user_who_logs_in_is_recognised_by_name]
- `authorize_access_token` raises `OAuthError` with the callback's `error`
  and `error_description` when the redirect back carries `error`, before
  any token request; a `state` with no stored flow data raises
  `MismatchingStateError` (`error` is `mismatching_state`), and the stored
  data is cleared either way. [source: authlib-src]
  (`starlette_client/apps.py` `authorize_access_token`)
  [pins: tests/api/test_oidc_login.py::test_a_state_that_matches_no_login_in_progress_logs_nobody_in]
- A token response without `id_token` comes back with no `userinfo` key and
  no error: the caller has to refuse it. [source: authlib-src]
  [pins: tests/api/test_oidc_login.py::test_an_answer_without_an_id_token_logs_nobody_in]
- A failed ID-token check raises a joserfc error (`joserfc.errors.JoseError`
  and its subclasses, such as `InvalidClaimError` and `ExpiredTokenError`).
  [source: authlib-src] [source: joserfc-src]
  [pins: tests/api/test_oidc_login.py::test_a_wrong_id_token_logs_nobody_in]
- `userinfo(token=...)` GETs the metadata's `userinfo_endpoint` with the
  access token as a bearer and returns its JSON as a `UserInfo`; it does not
  compare the answer's `sub` with the ID token's. [source: authlib-src]
  (`base_client/async_openid.py` `userinfo`)
- `types-Authlib` (typeshed, `1.9.12.20261218`) types the package for mypy;
  Authlib itself ships no `py.typed`. [source: pypi-types-authlib]
  [observed: `uv run mypy` on `src/rpg_tracker/api/oidc.py` without the stubs reported a missing-stubs error for `authlib.integrations.starlette_client`, 19 December 2026]
- `logout_redirect` and `validate_logout_response` implement RP-initiated
  logout against `end_session_endpoint`. [source: authlib-src]
  [source: authlib-doc-starlette]

### Authlib as a resource server

- Authlib ships `ResourceProtector` integrations only for Flask and Django
  under `authlib/integrations/`; there is none for Starlette or FastAPI.
  [source: authlib-src]
- Its framework-neutral validators are synchronous:
  `IntrospectTokenValidator` (RFC 7662; the user implements
  `introspect_token`) and `JWTBearerTokenValidator` (RFC 9068; the user
  implements `get_jwks`, and it checks `iss` and the resource server in
  `aud`). [source: authlib-src]
- `authlib.jose` emits a deprecation warning, "please use joserfc
  instead", adding "It will be compatible before version 2.0.0"; Authlib
  1.9.12 depends on `joserfc>=1.6.8`. [source: authlib-src]
- Authlib is BSD-3-Clause; its README also offers a paid commercial licence
  for commercial support, and says any project may use the BSD one.
  [source: authlib-readme] [source: pypi-authlib]

### PyJWT and joserfc

- `jwt.decode` with signature checking on raises `DecodeError` when no
  `algorithms` list is given, unless the key is a `PyJWK`, whose own
  algorithm is then the default; the docstring warns not to derive the list
  from the token. [source: pyjwt-src]
- `jwt.decode` checks `exp`, `nbf` and `iat` only when present; a token
  without `exp` passes unless `options={"require": ["exp", ...]}`.
  [source: pyjwt-src]
- `audience`, `issuer`, `subject` and `leeway` are arguments; with
  `verify_aud` on by default, a token with `aud` fails when no `audience` is
  given. [source: pyjwt-src]
- `PyJWKClient(uri)` caches the JWK set for `lifespan=300` s by default,
  optionally caches keys, refreshes once on an unknown `kid` after a 30 s
  cooldown, and fetches with blocking `urllib` (30 s timeout).
  [source: pyjwt-src]
- joserfc's `jwt.decode(value, key, algorithms)` checks the signature and
  parses claims but validates none; claims go through a separate
  `JWTClaimsRegistry(leeway=..., iss={...}, aud={...}).validate(...)`.
  [source: joserfc-src]

### Token introspection

- With RFC 7662 the resource server POSTs the token form-encoded to the
  provider's introspection endpoint and gets JSON whose required `active`
  boolean says whether the token is valid; the endpoint must itself require
  authorization, such as client credentials. [source: rfc7662]

### Other packages

- fastapi-users 15.0.5 (2026-03-27, MIT): its README says the project "is
  now in maintenance mode", with security and dependency updates but no new
  features, and a successor toolkit in the works; the repository is not
  archived. [source: fau-readme] [source: pypi-fastapi-users]
- fastapi-users keeps its own user database, with register, login,
  password reset and verify routes, header or cookie transports, and JWT,
  database or Redis strategies. Its OAuth is "social OAuth2 login" through
  the optional `httpx-oauth` extra, not validation of an external
  provider's tokens. [source: fau-readme] [source: fau-pyproject]
- httpx-oauth 0.17.0 (2026-05-13, MIT), an async OAuth client on `httpx`.
  [source: pypi-httpx-oauth]
- fastapi-oidc 0.1.0 (2026-06-15, MIT) verifies externally issued OIDC ID
  tokens and depends on `python-jose` and `requests`.
  [source: pypi-fastapi-oidc]
- fastapi-azure-auth 5.3.0 (2026-07-02, MIT) is specific to Entra ID and
  uses PyJWT. [source: pypi-fastapi-azure-auth]
- fastapi-keycloak-middleware 2.0.0 (2026-10-15) is Keycloak-specific,
  built on `python-keycloak`. [source: pypi-fastapi-keycloak-mw]
- starlette-oauth2-api's latest release is 0.2.6 of 2021-05-07.
  [source: pypi-starlette-oauth2-api]
- None of these was found to be a maintained, provider-neutral OIDC
  resource-server validator for FastAPI apart from fastapi-oidc.
  [unverified] Only the packages named were checked on PyPI.

## Where this project departs from the subject

- The notebook keeps only the login in progress in `SessionMiddleware`
  (its own cookie name, `https_only`, `SameSite=Lax`, 10 minutes, a
  per-process key), and keeps the session after login in its own store
  behind an id, because a signed cookie session cannot be ended from the
  server (above).
- It passes `redirect_uri` from a setting, not `request.url_for`, because it
  runs with proxy headers off and would build an `http` address.
- It compares the userinfo's `sub` with the ID token's itself (OpenID
  Connect Core §5.3.2), and refuses a token response without an ID token.
- It passes its own `claims_options`: the issuer it is configured with and
  its client id as a required audience (OpenID Connect Core §3.1.3.7),
  instead of Authlib's default, which takes the issuer from the discovery
  document and checks the audience only through `azp`.
- It empties the session before each new flow, so only one flow's data is
  ever in the cookie.

## Not covered

- Authelia as an OIDC provider: client registration, PKCE enforcement,
  token formats, introspection support.
- CSRF defences for a cookie session beyond `SameSite=Lax`.
- Behaviour of a browser with a cookie over 4 KB.
- Authlib 1.10 pre-releases.
