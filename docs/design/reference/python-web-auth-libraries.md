---
type: Reference
title: "Authentication building blocks for a FastAPI server: fastapi.security, Starlette sessions, Authlib and others"
description: What fastapi.security's classes do and do not do at request time, how Starlette's SessionMiddleware stores and scopes its cookie, how Authlib's Starlette OAuth client runs an OIDC code flow, what PyJWT, joserfc and token introspection offer a resource server, which FastAPI auth packages are maintained, and how a WebSocket handshake carries credentials.
subject_version: "FastAPI 0.168.1, Starlette 1.10.0, Authlib 1.10.0, joserfc 1.8.0, PyJWT 2.15.1, itsdangerous 2.2.0, uvicorn 0.56.0; the testing section: Authlib 1.9.12, httpx2 2.18.1, Starlette 1.11.2"
valid_for: "FastAPI 0.168.x, Starlette 1.x, Authlib 1.10.x"
generated:
  by: process:researching-references
  at: 2026-12-18T22:00:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T23:00:00+00:00
  - by: process:researching-references
    at: 2026-12-19T12:00:00+00:00
  - by: process:researching-references
    at: 2026-12-22T18:26:00+01:00
  - by: process:researching-references
    at: 2026-12-23T12:45:08+01:00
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
    title: Authlib 1.10.0 wheel, authlib/integrations/starlette_client/, authlib/integrations/base_client/, authlib/integrations/httpx_client/, authlib/oidc/core/claims.py, authlib/oauth2/
    resource: https://github.com/authlib/authlib/tree/v1.10.0/authlib
    accessed: 2026-12-23
  - id: authlib-changelog
    title: Authlib 1.10.0 docs, docs/upgrades/changelog.rst, Version 1.10.0, Breaking changes, Client
    resource: https://github.com/authlib/authlib/blob/v1.10.0/docs/upgrades/changelog.rst
    accessed: 2026-12-23
  - id: authlib-doc-starlette
    title: Authlib 1.10.0 docs, docs/oauth2/client/web/starlette.rst and fastapi.rst
    resource: https://github.com/authlib/authlib/blob/v1.10.0/docs/oauth2/client/web/starlette.rst
    accessed: 2026-12-23
  - id: authlib-doc-web
    title: Authlib 1.10.0 docs, docs/oauth2/client/web/index.rst (flow, OAuth 2.0 Code Challenge, OpenID Connect & UserInfo)
    resource: https://github.com/authlib/authlib/blob/v1.10.0/docs/oauth2/client/web/index.rst
    accessed: 2026-12-23
  - id: authlib-readme
    title: Authlib 1.10.0 README.md, License
    resource: https://github.com/authlib/authlib/blob/v1.10.0/README.md
    accessed: 2026-12-23
  - id: pypi-authlib
    title: PyPI JSON, authlib
    resource: https://pypi.org/pypi/authlib/json
    accessed: 2026-12-23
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
  - id: authlib-tests
    title: Authlib 1.9.12 source, tests/clients/test_starlette/test_oauth_client.py and test_user_mixin.py, tests/clients/asgi_helper.py and tests/clients/util.py
    resource: https://github.com/authlib/authlib/tree/v1.9.12/tests/clients
    accessed: 2026-12-22
  - id: httpx2-transports
    title: httpx2 2.18.1 docs, Transports (docs/advanced/transports.md)
    resource: https://github.com/pydantic/httpx2/blob/v2.18.1/docs/advanced/transports.md
    accessed: 2026-12-22
  - id: httpx2-third-party
    title: httpx2 2.18.1 docs, Third Party Packages (docs/third_party_packages.md)
    resource: https://github.com/pydantic/httpx2/blob/v2.18.1/docs/third_party_packages.md
    accessed: 2026-12-22
  - id: pypi-respx
    title: PyPI JSON, respx
    resource: https://pypi.org/pypi/respx/json
    accessed: 2026-12-22
  - id: pypi-pytest-httpx
    title: PyPI JSON, pytest_httpx
    resource: https://pypi.org/pypi/pytest_httpx/json
    accessed: 2026-12-22
  - id: pypi-httpx2-pytest
    title: PyPI JSON, httpx2-pytest
    resource: https://pypi.org/pypi/httpx2-pytest/json
    accessed: 2026-12-22
  - id: pypi-pytest-httpx2
    title: PyPI JSON, pytest-httpx2
    resource: https://pypi.org/pypi/pytest-httpx2/json
    accessed: 2026-12-22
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
  maintenance of the packages named; testing the login without a login
  service (added 22 December 2026).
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
- Authlib 1.10.0 was uploaded 2026-12-21. [source: pypi-authlib]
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
- PKCE is on when `client_kwargs` has a `code_challenge_method`, `S256` or
  `plain`; any other value raises `ValueError`. Authlib generates a
  48-character `code_verifier`. [source: authlib-changelog]
  [source: authlib-doc-web] [source: authlib-src]
- With `openid` in the scope, `authorize_redirect` generates a nonce.
  [source: authlib-src]
- `authorize_redirect` stores `state`, `redirect_uri`, `code_verifier` and
  `nonce` under `_state_<name>_<state>` in `request.session`, so it needs
  `SessionMiddleware`; its FastAPI page adds it "to save temporary code &
  state in session". [source: authlib-src] [source: authlib-doc-starlette]
- Each start adds an entry, with an expiry an hour on, after removing the
  expired ones and, when the session is a cookie and no cache is set, the
  oldest past four, so at most five are kept. A callback removes its own
  entry when its `state` matches, not when it carries an `error`. The
  authorization `url` is no longer stored. [source: authlib-src]
  (`base_client/framework_integration.py`, `starlette_client/integration.py`
  and `apps.py`) In 1.9.12 the Starlette client
  kept only the newest entry; an earlier version of this page said it kept
  them all, which was wrong.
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
- ID token validation fetches `jwks_uri` from the metadata (re-fetching on
  an unknown key id, at most once a minute), allows the provider's
  `id_token_signing_alg_values_supported` without `none` (default `RS256`),
  requires `iss`, `sub`, `aud`, `exp` and `iat`, checks `iss` against the
  metadata's issuer, the time claims with 120 s leeway by default, the
  nonce and `at_hash`. It decodes with joserfc. [source: authlib-src]
- `aud` must be or contain the client id, whatever `azp` says; an `aud`
  list of several needs an `azp` equal to the client id. Up to 1.9.12 a
  matching `azp` was enough. [source: authlib-src] (`oidc/core/claims.py`
  `validate_aud`, `validate_azp`) [source: authlib-changelog]
  [pins: tests/api/test_oidc_login.py::test_a_wrong_id_token_logs_nobody_in]
- `claims_options` passed to `authorize_access_token` no longer drop the
  issuer check: it is added unless they check the issuer themselves.
  [source: authlib-src] (`base_client/sync_openid.py` `_get_claims_options`)
- An `issuer` given to `register` is the one the discovery document must
  name exactly, and so the `iss` every ID token must carry; the document
  does not replace it. Without one, the document must name an issuer the
  metadata URL can be built from. A document that names another issuer, or
  none, raises `MismatchingIssuerError` (an `OAuthError`) where it is first
  fetched, which is `authorize_redirect`. [source: authlib-src]
  (`base_client/sync_app.py` `_update_server_metadata`)
  [source: authlib-changelog] [source: authlib-doc-web]
  [pins: tests/api/test_oidc_login.py::test_a_discovery_document_without_the_configured_issuer_starts_no_login]
- With `client_secret_basic`, the default, the client URL-encodes the client
  id and the secret before it sends them (RFC 6749 §2.3.1), so it must be
  given them as they are, not already encoded; `encode_client_credentials=False`
  turns that off. Up to 1.9.12 it sent them raw. [source: authlib-changelog]
  [source: authlib-src] (`oauth2/auth.py` `encode_client_secret_basic`)
  [pins: tests/api/test_oidc_login.py::test_a_user_who_logs_in_is_recognised_by_name]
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
  `MismatchingStateError` (`error` is `mismatching_state`).
  [source: authlib-src]
  (`starlette_client/apps.py` `authorize_access_token`)
  [pins: tests/api/test_oidc_login.py::test_a_state_that_matches_no_login_in_progress_logs_nobody_in]
- A token response without `id_token` comes back with no `userinfo` key and
  no error: the caller has to refuse it. [source: authlib-src]
  [pins: tests/api/test_oidc_login.py::test_an_answer_without_an_id_token_logs_nobody_in]
- A failed ID-token check raises `InvalidIDTokenError`, an `OAuthError` whose
  `error` and `description` come from the joserfc error, its `__cause__`. Up
  to 1.9.12 the joserfc error itself was raised. [source: authlib-src]
  [source: authlib-changelog]
  [pins: tests/api/test_oidc_login.py::test_a_wrong_id_token_logs_nobody_in]
- `userinfo(token=...)` GETs the metadata's `userinfo_endpoint` with the
  access token as a bearer and returns its claims as a `UserInfo`, from JSON
  or from a signed JWT (`application/jwt`), whose signature, `iss` and `aud`
  it checks. When the token holds the ID token's claims, it compares the
  `sub` with theirs. A failure raises `InvalidUserInfoError`, an
  `OAuthError`: with the joserfc error as `__cause__` for a signed answer,
  without a cause for another `sub`, and for an unsigned answer when
  `userinfo_signed_response_alg` was given to `register`. [source: authlib-src]
  (`base_client/async_openid.py` `userinfo`, `sync_openid.py`
  `_check_userinfo_sub`) [source: authlib-doc-web]
  [pins: tests/api/test_oidc_login.py::test_a_userinfo_for_someone_else_logs_nobody_in, tests/api/test_oidc_login.py::test_a_signed_userinfo_for_another_client_logs_nobody_in]
- Authlib ships its own type hints (`py.typed`) from 1.10.0, so the
  `types-Authlib` stubs are not needed. [source: authlib-src]
  [observed: `uv run mypy` with Authlib 1.10.0 and without the stubs, 23 December 2026]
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
  1.10.0 depends on `joserfc>=1.6.8`. [source: authlib-src]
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

### Testing the login without a login service

- The notebook's login reaches the login service only through the httpx2 transport it is given, so a test passes an in-memory one (above, the `transport` claim). Each application built with `create_app` registers its own Authlib client, so each test's application fetches the discovery document afresh. [source: authlib-src] (the metadata cache is per client object) [observed: `OAuth()` and `register` in `OidcRoutes.__init__`, `src/whatshisname/api/oidc.py`]
- Authlib's documentation says nothing about testing an application that uses its client. [observed: `grep -rni "test\|mock"` over `docs/` of the v1.9.12 source, whose only hit on the subject is a signing helper for ID-JAG grants] Its own Starlette client tests pass `httpx2.ASGITransport` over `AsyncPathMapDispatch`, a small ASGI application that answers each path with a canned body, in `client_kwargs`. In `test_oauth_client.py` the token answers carry no ID token, and the tests that fetch a discovery document validate none; `test_user_mixin.py` signs ID tokens with joserfc (HS256 and RS256) and calls `parse_id_token` directly, with the key set given or fetched through the same kind of transport. [source: authlib-tests] (`tests/clients/test_starlette/test_oauth_client.py`, `test_user_mixin.py`, `tests/clients/asgi_helper.py`, `tests/clients/util.py` `get_bearer_token`)
- httpx2's own way to answer requests in a test is `MockTransport`, which "accepts a handler function" mapping each request to a response; for more, its documentation points to two plugins, httpx2-pytest (a fork of pytest-httpx) and pytest-HTTPX2 (built on respx). [source: httpx2-transports] (Mock transports) [source: httpx2-third-party] (Plugins)
- respx 0.23.1 (8 April 2026) requires `httpx>=0.25` and calls itself a utility for "the Python HTTPX and HTTP Core libraries"; pytest-httpx 0.36.2 requires `httpx==0.28.*`; httpx2-pytest 2.0.0 requires `httpx2==2.*`, and pytest-httpx2 1.0.0 requires respx. [source: pypi-respx] [source: pypi-pytest-httpx] [source: pypi-httpx2-pytest] [source: pypi-pytest-httpx2] None of them is installed here; a transport passed in needs none. [observed: `uv.lock`] Whether respx alone mocks httpx2 was not tried. [unverified]
- `tests/fakes/oidc_provider.py` is an OpenID Connect provider in memory, behind `httpx2.MockTransport`: it answers discovery, the key set, the token endpoint (checking the client's secret, the code, the redirect URI and the PKCE verifier) and userinfo, and signs ID tokens with one RSA key per test run, through joserfc. The test plays the browser, reading the notebook's redirect and calling `authorize` for a code. Attributes change its answers: other ID-token claims, no ID token, a signed userinfo, changed discovery entries, an HTML page for discovery, or no answer from any endpoint. [observed: `tests/fakes/oidc_provider.py`, 23 December 2026] [pins: tests/api/test_oidc_login.py::test_a_user_who_logs_in_is_recognised_by_name, tests/api/test_oidc_login.py::test_a_wrong_id_token_logs_nobody_in]
- The ported practice asks a fake to have tests of its own, and a contract suite run against both the real implementation and the fake by the fake's owners. ([unit test design](unit-test-design-and-doubles.md), [test sizes and levels](test-sizes-and-levels.md#integration-and-contract-tests)) This fake has neither: no test exercises it apart from the login's, and no suite runs against a real provider. Its docstring names Authlib's client, which checks every answer, as what keeps it honest. [observed: `tests/fakes/oidc_provider.py` and `grep -rn oidc_provider tests`, 22 December 2026]
- Authlib's checks cover what the client verifies (state, nonce, ID token signature and claims, above), not what the provider decides: which requests the token endpoint refuses and how, and what userinfo holds, are the fake's own guesses at Authelia. [observed: the fake's `_token` and `_userinfo`] Authelia's behaviour is on [its own page](authelia.md).
- The fake clock, by contrast, shares one test with the real `time.monotonic`, which runs against both. [observed: `tests/fakes/clock.py`] [pins: tests/api/test_login_sessions.py::test_a_clock_reads_floats_that_never_go_backwards]
- The fake's ID tokens take `iat` and `exp` from the real `time.time()`; the test's fake clocks move only the notebook's login sessions and its loop guard. [observed: `FakeOidcProvider._id_token`, `OidcLogin.clock`, `OidcLogin.login_session_clock`]
- In a test, the login-in-progress cookie and the login-session cookie travel between the start, the callback and later calls in the httpx2 client's cookie store; the login-session cookie is `Secure`, so those tests use an `https` base URL ([testing a FastAPI application in-process](fastapi-in-process-tests.md#exceptions-streamed-bodies-cookies)). [pins: tests/api/test_oidc_login.py::test_a_user_who_logs_in_is_recognised_by_name]
- A test that is not about the login builds the application with a developer's fixed name (`AS_DEVELOPER`), and one that checks a refusal builds it with the notebook's own login and no fake, since nothing reaches the login service until someone logs in. [observed: `tests/support/login.py`] [pins: tests/api/test_forgery.py::test_a_request_without_a_login_is_refused_for_the_login_first, tests/api/test_login.py::test_a_route_the_description_lists_is_still_refused_without_a_login]

## Where this project departs from the subject

- The notebook keeps only the login in progress in `SessionMiddleware`
  (its own cookie name, `https_only`, `SameSite=Lax`, 10 minutes, a
  per-process key), and keeps the session after login in its own store
  behind an id, because a signed cookie session cannot be ended from the
  server (above).
- It passes `redirect_uri` from a setting, not `request.url_for`, because it
  runs with proxy headers off and would build an `http` address.
- It refuses a token response without an ID token, which Authlib lets pass.
- It empties the session before each new flow, so only one flow's data is
  ever in the cookie.

## Not covered

- Authelia as an OIDC provider: client registration, PKCE enforcement,
  token formats, introspection support.
- CSRF defences for a cookie session beyond `SameSite=Lax`.
- Behaviour of a browser with a cookie over 4 KB.
- Whether the fake provider's token and userinfo answers match Authelia's: a contract suite run against both, with Authelia in a container (a large test), would settle it.
