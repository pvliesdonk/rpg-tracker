---
type: Reference
title: "Login libraries for a SvelteKit client: better-auth, Auth.js, Lucia and oidc-client-ts"
description: What better-auth, Auth.js for SvelteKit, Lucia (with arctic and oslo) and oidc-client-ts are, their versions and status, what runtime and storage each needs, whether each works in a SvelteKit single-page build with no server, and whether each can sign in against a generic OpenID Connect provider such as Authelia.
subject_version: "better-auth 1.7.31, @auth/sveltekit 1.11.3 (@auth/core 0.41.3), lucia 3.2.2, arctic 3.7.0, oslo 1.2.1, oidc-client-ts 3.5.0, @sveltejs/kit 3.5.3, @sveltejs/adapter-static 4.0.1; Authelia 4.39.28 and PyJWT 2.15.1 for one facet each"
valid_for: "better-auth 1.7.x, @auth/sveltekit 1.x, oidc-client-ts 3.x, SvelteKit 3.x"
generated:
  by: process:researching-references
  at: 2026-12-18T22:00:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T23:00:00+00:00
status: stable
sources:
  - id: npm-registry
    title: npm registry metadata (dist-tags, time, license, deprecated, engines, peerDependencies, exports) for each package named on this page
    resource: https://registry.npmjs.org/better-auth
    accessed: 2026-12-18
  - id: gh-repos
    title: GitHub API repository metadata (archived, pushed_at, licence) for each repository named on this page, and the authts organisation's repository list
    resource: https://api.github.com/repos/better-auth/better-auth
    accessed: 2026-12-18
  - id: ba-intro
    title: better-auth 1.7.31 docs, introduction.mdx and README.md
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/introduction.mdx
    accessed: 2026-12-18
  - id: ba-install
    title: better-auth 1.7.31 docs, installation.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/installation.mdx
    accessed: 2026-12-18
  - id: ba-database
    title: better-auth 1.7.31 docs, concepts/database.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/concepts/database.mdx
    accessed: 2026-12-18
  - id: ba-session
    title: better-auth 1.7.31 docs, concepts/session-management.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/concepts/session-management.mdx
    accessed: 2026-12-18
  - id: ba-cookies
    title: better-auth 1.7.31 docs, concepts/cookies.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/concepts/cookies.mdx
    accessed: 2026-12-18
  - id: ba-client
    title: better-auth 1.7.31 docs, concepts/client.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/concepts/client.mdx
    accessed: 2026-12-18
  - id: ba-sveltekit
    title: better-auth 1.7.31 docs, integrations/svelte-kit.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/integrations/svelte-kit.mdx
    accessed: 2026-12-18
  - id: ba-generic-oauth
    title: better-auth 1.7.31 docs, plugins/generic-oauth.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/plugins/generic-oauth.mdx
    accessed: 2026-12-18
  - id: ba-jwt
    title: better-auth 1.7.31 docs, plugins/jwt.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/plugins/jwt.mdx
    accessed: 2026-12-18
  - id: ba-oauth-provider
    title: better-auth 1.7.31 docs, plugins/oauth-provider/index.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/plugins/oauth-provider/index.mdx
    accessed: 2026-12-18
  - id: ba-plugins-other
    title: better-auth 1.7.31 docs, plugins/bearer.mdx, plugins/api-key/index.mdx and plugins/device-authorization.mdx
    resource: https://github.com/better-auth/better-auth/blob/v1.7.31/docs/content/docs/plugins/device-authorization.mdx
    accessed: 2026-12-18
  - id: ba-blog
    title: better-auth 1.7.31 blog, authjs-joins-better-auth.mdx (2025-09-22) and better-auth-joins-vercel.mdx (2026-07-07)
    resource: https://github.com/better-auth/better-auth/tree/v1.7.31/docs/content/blogs
    accessed: 2026-12-18
  - id: na-readme
    title: nextauthjs/next-auth, README.md (default branch)
    resource: https://github.com/nextauthjs/next-auth/blob/main/README.md
    accessed: 2026-12-18
  - id: na-sveltekit
    title: "@auth/sveltekit 1.11.3 source, packages/frameworks-sveltekit/src/lib/index.ts"
    resource: https://github.com/nextauthjs/next-auth/blob/%40auth/sveltekit%401.11.3/packages/frameworks-sveltekit/src/lib/index.ts
    accessed: 2026-12-18
  - id: na-core
    title: "@auth/core at tag @auth/sveltekit@1.11.3, packages/core/src/index.ts (session options), src/jwt.ts, src/providers/oauth.ts (checks)"
    resource: https://github.com/nextauthjs/next-auth/blob/%40auth/sveltekit%401.11.3/packages/core/src/jwt.ts
    accessed: 2026-12-18
  - id: na-oauth-guide
    title: Auth.js docs at tag @auth/sveltekit@1.11.3, docs/pages/guides/configuring-oauth-providers.mdx
    resource: https://github.com/nextauthjs/next-auth/blob/%40auth/sveltekit%401.11.3/docs/pages/guides/configuring-oauth-providers.mdx
    accessed: 2026-12-18
  - id: na-refresh-guide
    title: Auth.js docs at tag @auth/sveltekit@1.11.3, docs/pages/guides/refresh-token-rotation.mdx
    resource: https://github.com/nextauthjs/next-auth/blob/%40auth/sveltekit%401.11.3/docs/pages/guides/refresh-token-rotation.mdx
    accessed: 2026-12-18
  - id: lucia-readme
    title: lucia-auth/lucia, README (default branch, via the GitHub readme API)
    resource: https://github.com/lucia-auth/lucia/blob/main/README
    accessed: 2026-12-18
  - id: arctic-readme
    title: pilcrowonpaper/arctic, README (default branch, via the GitHub readme API)
    resource: https://github.com/pilcrowonpaper/arctic/blob/main/README
    accessed: 2026-12-18
  - id: oslo-readme
    title: pilcrowonpaper/oslo, README.md (default branch)
    resource: https://github.com/pilcrowonpaper/oslo/blob/main/README.md
    accessed: 2026-12-18
  - id: oidcts-readme
    title: oidc-client-ts v3.5.0, README.md and docs/index.md
    resource: https://github.com/authts/oidc-client-ts/blob/v3.5.0/README.md
    accessed: 2026-12-18
  - id: oidcts-settings
    title: oidc-client-ts v3.5.0 source, src/OidcClientSettings.ts and src/UserManagerSettings.ts
    resource: https://github.com/authts/oidc-client-ts/blob/v3.5.0/src/UserManagerSettings.ts
    accessed: 2026-12-18
  - id: oidcts-usermanager
    title: oidc-client-ts v3.5.0 source, src/UserManager.ts and src/User.ts
    resource: https://github.com/authts/oidc-client-ts/blob/v3.5.0/src/User.ts
    accessed: 2026-12-18
  - id: oidcts-protocols
    title: oidc-client-ts 3.5.0, docs/protocols/ (silent-refresh-token-in-iframe-flow.md, demonstrating-proof-of-possession.md) and src/IndexedDbDPoPStore.ts
    resource: https://github.com/authts/oidc-client-ts/tree/v3.5.0/docs/protocols
    accessed: 2026-12-18
  - id: kit-adapter-static
    title: SvelteKit docs, Static site generation (adapter-static)
    resource: https://svelte.dev/docs/kit/adapter-static
    accessed: 2026-12-18
  - id: kit-spa
    title: SvelteKit docs, Single-page apps
    resource: https://svelte.dev/docs/kit/single-page-apps
    accessed: 2026-12-18
  - id: kit-hooks
    title: SvelteKit docs, Hooks
    resource: https://svelte.dev/docs/kit/hooks
    accessed: 2026-12-18
  - id: kit-page-options
    title: SvelteKit docs, Page options (prerender)
    resource: https://svelte.dev/docs/kit/page-options
    accessed: 2026-12-18
  - id: kit-adapter-node
    title: SvelteKit docs, Node servers (adapter-node)
    resource: https://svelte.dev/docs/kit/adapter-node
    accessed: 2026-12-18
  - id: kit-auth
    title: SvelteKit docs, Auth
    resource: https://svelte.dev/docs/kit/auth
    accessed: 2026-12-18
  - id: authelia
    title: Authelia v4.39.28 docs, configuration/identity-providers/openid-connect/clients.md and provider.md
    resource: https://github.com/authelia/authelia/tree/v4.39.28/docs/content/configuration/identity-providers/openid-connect
    accessed: 2026-12-18
  - id: pyjwt-algorithms
    title: PyJWT 2.15.1, docs/algorithms.rst and docs/usage.rst (PyJWKClient)
    resource: https://github.com/jpadilla/pyjwt/blob/2.15.1/docs/algorithms.rst
    accessed: 2026-12-18
---

# Login libraries for a SvelteKit client: better-auth, Auth.js, Lucia and oidc-client-ts

What four JavaScript login libraries are, what each one needs at runtime,
and whether a SvelteKit client built with `adapter-static` as a single-page
app (no JavaScript server at runtime) can use it. It records the libraries,
not a choice between them. Out of scope: the libraries' sign-in UIs,
passkeys, two-factor, organisations, and every provider other than a
generic OpenID Connect one.

## Scope

- Covers: version, status, runtime and storage of each library; whether it
  can be an OpenID Connect client of a generic provider; better-auth's JWKS
  for a non-JavaScript service; what a SvelteKit static build runs.
- Does not cover: Authelia beyond its client and CORS options (its
  forward-auth side is in [traefik-forward-auth.md](traefik-forward-auth.md)),
  token validation in Python, better-auth plugins not named below.
- Depended on by: nothing yet. Written for the login research of #267.

## Claims

### Versions, dates and status

- better-auth: `latest` is 1.7.31, published 2026-12-18; a 1.8.0 line is in
  beta (1.8.0-beta.13, 2026-12-07); licence MIT. [source: npm-registry]
  The repository is not archived and was last pushed on 2026-12-18.
  [source: gh-repos]
- better-auth's own blog announced on 2026-07-07 that "Better Auth is
  joining Vercel". [source: ba-blog]
- `@auth/sveltekit`: `latest` is 1.11.3, published 2026-07-20, with
  `@auth/core` 0.41.3 from the same day; licence ISC. [source: npm-registry]
  The `next-auth` repository was last pushed on 2026-07-22. [source: gh-repos]
- Since 2025-09-22 the Better Auth team maintains Auth.js, promising
  "security patches and urgent issues", and recommends new projects start
  with Better Auth "unless there are some very specific feature gaps (most
  notably stateless session management without a database)".
  [source: ba-blog] The `next-auth` README carries the same notice.
  [source: na-readme]
- The source of `@auth/sveltekit` 1.11.3 opens with "`@auth/sveltekit` is
  currently experimental. The API _might_ change." [source: na-sveltekit]
- `@auth/sveltekit` 1.11.3 declares the peer dependency
  `@sveltejs/kit: ^1.0.0 || ^2.0.0`; SvelteKit's `latest` is 3.5.3
  (2026-12-14), outside that range. [source: npm-registry] Whether it works
  on SvelteKit 3 regardless is [unverified]; installing it beside kit 3.x
  and running its sign-in flow would settle it.
- Lucia: "Lucia was deprecated on March 2025. See code/auth_session.ts for
  a complete, single-file replacement for the NPM package"; the README
  points to the Auth Book for the rest. [source: lucia-readme] npm marks
  `lucia` 3.2.2 (2024-10-20) deprecated. [source: npm-registry]
- arctic (OAuth 2.0 client library by the same author): "Arctic was
  deprecated on July 2026. Some example code (with comments) to replace
  the package can be found under /code." [source: arctic-readme] Its npm
  `latest` 3.7.0 (2025-05-21) carries the deprecation message "Package no
  longer supported." [source: npm-registry]
- oslo: "This package has been deprecated. Please use the packages
  published under the Oslo project (oslojs.dev) instead." [source: oslo-readme]
  npm `latest` is 1.2.1 (2024-06-26), marked deprecated. [source: npm-registry]
- oidc-client-ts: `latest` is 3.5.0, published 2026-03-13; licence
  Apache-2.0; it depends only on `jwt-decode`. [source: npm-registry] The
  repository is not archived and was last pushed on 2026-09-01.
  [source: gh-repos]
- oidc-client-ts is a fork of `IdentityModel/oidc-client-js`, "which halted
  its development in June 2021"; it "will focus only on protocols that
  continue to have support in OAuth 2.1", and "the implicit grant is not
  supported". [source: oidcts-readme]

### What a SvelteKit static build runs

- `adapter-static` prerenders the site "as a collection of static files";
  with its `fallback` option it builds a single-page app.
  [source: kit-adapter-static]
- SvelteKit's single-page-app docs make `adapter-static` the choice only
  when the app has no server-side logic: "If you don't have any server-side
  logic (i.e. `+page.server.js`, `+layout.server.js` or `+server.js` files)
  you can use `adapter-static`". [source: kit-spa] (Usage)
- The `handle` hook in `hooks.server.js` runs whenever "the SvelteKit
  server receives a request", including during prerendering at build time;
  "Requests for static assets — which includes pages that were already
  prerendered — are _not_ handled by SvelteKit." [source: kit-hooks] (handle)
  A static build therefore runs `handle` only while building, never for a
  user's request.
- `prerender` also applies to `+server.js` files; a prerenderable one is
  written out as a file at build time. [source: kit-page-options]
  (Prerendering server routes)
- "Pages with actions cannot be prerendered, because a server must be able
  to handle the action `POST` requests." [source: kit-page-options]
  (prerender > When not to prerender)
- SvelteKit's Auth page puts every auth integration point on the server:
  auth cookies are checked in `handle` and the user stored in `locals`, and
  "Prerendered pages and static assets are served without invoking
  `handle`, so they can't be protected this way." [source: kit-auth]
- The same page names one library, Better Auth, through the Svelte CLI's
  setup option, and Pilcrow's Auth Book and Lucia's `auth_session.ts` as
  guides for writing one's own. [source: kit-auth] (Libraries, Guides)
- `adapter-node` builds "a standalone Node server", started with
  `node build` and needing the production `node_modules`.
  [source: kit-adapter-node] (Deploying)

### better-auth

- better-auth is "a framework-agnostic, universal authentication and
  authorization framework for TypeScript", extended by plugins.
  [source: ba-intro]
- The installation guide says "Better Auth requires a database to store
  user data", with examples for SQLite (`better-sqlite3`), PostgreSQL
  (`pg`) and MySQL (`mysql2`). [source: ba-install] (Configure Database)
- Its built-in Kysely adapter covers SQLite/D1, PostgreSQL, MySQL and MSSQL;
  Prisma, Drizzle and MongoDB have adapters of their own. Its core schema
  is four tables: `user`, `session`, `account`, `verification`.
  [source: ba-database] The package also exports `better-auth/adapters/memory`.
  [source: npm-registry] (exports of 1.7.31)
- With no database configured, better-auth runs in a stateless mode: the
  session lives in a signed or encrypted cookie that the server verifies
  without a lookup, and "most plugins will require a database".
  [source: ba-session] (Stateless Session Management) [source: ba-install]
  The Auth.js announcement of 2025-09-22 still named stateless sessions as
  a gap; the 1.7.31 docs describe the mode, so it arrived between the two.
  [source: ba-blog] [source: ba-session] Which release added it is
  [unverified]; better-auth's changelog would settle it.
- The docs call it "one of the biggest drawbacks of stateless sessions"
  that "you can't invalidate session easily"; changing the cookie-cache
  version invalidates all of them, and adding secondary storage (Redis)
  makes revocation possible again. [source: ba-session] (Versioning
  Stateless Sessions, Stateless with Secondary Storage)
- The server is mounted in a JavaScript framework or runtime (the install
  guide's tabs: Next.js, Nuxt, SvelteKit, Hono, Cloudflare Workers, Express,
  Elysia and others); no non-JavaScript server is mentioned in the pages
  read. [source: ba-install]
- In SvelteKit, better-auth is mounted in `hooks.server.ts` with
  `svelteKitHandler({ event, resolve, auth, building })`, and the session is
  read there with `auth.api.getSession` into `event.locals`.
  [source: ba-sveltekit] That hook only serves requests when a SvelteKit
  server is running (see above), so this integration needs an adapter with a
  server, such as `adapter-node`. [source: kit-hooks]
- The browser client is `createAuthClient` from `better-auth/svelte`; it
  keeps reactive state in nanostores. [source: ba-sveltekit] It takes the
  `baseURL` of "your auth server", which may be omitted when that server
  runs on the client's own domain. [source: ba-client] The client is a
  client of a better-auth server; the docs read describe no other server it
  can talk to. [source: ba-client]
- Cookies: `session_token` holds an opaque, signed session identifier;
  `session_data` exists only with `session.cookieCache` and is encoded as
  `compact` (default, base64url with HMAC), `jwt` (HS256 by default) or
  `jwe` [source: ba-session] (Cookie Cache Strategies); names take the prefix `better-auth` by default (`better-auth.session_token`).
  "All cookies are `httpOnly` and `secure` when the server is running in
  production mode." [source: ba-cookies]
- With `cookieCache` enabled, a revoked session can remain active on other
  devices until the cache's `maxAge` expires. [source: ba-session]
  (Session Caching > Cookie Cache)

### better-auth plugins

- Generic OAuth adds "any OAuth 2.0 or OpenID Connect (OIDC) provider",
  "with PKCE and issuer validation enabled by default"; a `discoveryUrl`
  pointing at the provider's `.well-known/openid-configuration` supplies
  the endpoints, and ID tokens are then verified against the provider's
  JWKS. [source: ba-generic-oauth] The plugin's callback is
  `${baseURL}/api/auth/callback/:providerId` on the better-auth server, so
  the code exchange happens server-side. [source: ba-generic-oauth]
  (Handle OAuth Callback)
- The pages read name Keycloak, Okta, Auth0 and Microsoft Entra ID as
  examples for Generic OAuth, not Authelia. [source: ba-generic-oauth] That
  Authelia works through `discoveryUrl` is [unverified]; a sign-in against a
  test Authelia would settle it.
- OAuth Provider (`@better-auth/oauth-provider` 1.7.31) makes the
  better-auth server an OAuth 2.1 and OpenID Connect provider, with PKCE
  `S256` required by default and JWT access tokens only when a resource is
  named and the JWT plugin is on. [source: ba-oauth-provider] [source: npm-registry]
- The v1.7.31 docs have no OIDC Provider page; OAuth Provider covers OpenID
  Connect. [observed: GitHub contents API, no
  `docs/content/docs/plugins/oidc-provider.mdx` at tag v1.7.31] What became
  of the older plugin is [unverified]; the changelog would settle it.
- JWT plugin: it "provides endpoints to retrieve a JWT token and a JWKS
  endpoint to verify the token" and "is not meant as a replacement for the
  session"; tokens come from `/api/auth/token` or the `set-auth-jwt`
  response header of `getSession`. [source: ba-jwt]
- The JWT plugin's tokens "can be verified in your own service, without the
  need for an additional verify call or database check", using the public
  keys at `/api/auth/jwks`; fetch the JWKS again when an unknown `kid`
  arrives. [source: ba-jwt] (Verifying the token)
- Defaults of those tokens: algorithm EdDSA on Ed25519 (the options also
  list Ed448, ES256, PS256 and ES512), issuer and audience the `BASE_URL`, lifetime 15 minutes,
  and the whole user object in the payload unless `definePayload` changes
  it. [source: ba-jwt]
- The JWT plugin stores its keys in a `jwks` database table by default, and
  accepts a custom adapter to keep them elsewhere (Redis, in memory).
  [source: ba-jwt] (Schema, Custom Adapter) Whether the JWT plugin works in
  stateless mode, with no database and no custom adapter, is [unverified];
  the pages read do not say, and a run of better-auth without a database
  with `jwt()` enabled would settle it.
- With the JWT plugin's `sessionCookieCache: true` and the cookie cache's
  `jwt` strategy, the `session_data` cookie is also verifiable with the
  JWKS; the `session_token` cookie stays opaque. [source: ba-cookies]
  [source: ba-session]
- The JWT plugin's verification examples use the JavaScript `jose` library;
  the pages read say nothing about verifying from Python or any other
  non-JavaScript service. [source: ba-jwt]
- PyJWT 2.15.1 lists EdDSA (Ed25519 and Ed448) and ES256 among its
  algorithms, and its `PyJWKClient` fetches keys from a JWKS endpoint.
  [source: pyjwt-algorithms] That PyJWT's JWKS client verifies a
  better-auth token end to end is [unverified]; a test against a running
  better-auth would settle it.
- Bearer sends the session token in an `Authorization` header instead of a
  cookie, "intended only for APIs that don't support cookies"; its example
  keeps the token in `localStorage`. [source: ba-plugins-other]
- API Key (`@better-auth/api-key`) and Device Authorization (RFC 8628) both
  need a database migration. [source: ba-plugins-other] [source: npm-registry]

### Auth.js for SvelteKit

- `SvelteKitAuth(...)` returns a `handle` that is re-exported from
  `src/hooks.server.ts`; the session is read with `event.locals.auth()`
  in server `load` functions; the callback URL is
  `[origin]/auth/callback/[provider]`; sign-in and sign-out components use
  server form actions. [source: na-sveltekit] It therefore needs a running
  SvelteKit server. [source: kit-hooks] [source: kit-page-options]
- Auth.js is built "for authentication in modern applications with any
  framework on any platform in any JS runtime"; `@auth/sveltekit` offers
  lazy initialisation for Cloudflare Workers. [source: na-readme]
  [source: na-sveltekit]
- Database: optional. The default session strategy is `"jwt"`, "an
  encrypted JWT (JWE) in the session cookie"; with an `adapter` it defaults
  to `"database"`, where the cookie holds only a `sessionToken`.
  Session `maxAge` defaults to 30 days. [source: na-core] (session.strategy)
- The JWT is encrypted with `dir` and `A256CBC-HS512`, the key derived from
  `AUTH_SECRET`. [source: na-core] (jwt.ts)
- A generic OpenID Connect provider is configured with `type: "oidc"` and
  an `issuer` "to infer the .well-known/openid-configuration URL"; OAuth
  `checks` accept `pkce`, `state` and, for OIDC, `nonce`.
  [source: na-oauth-guide] [source: na-core]
- `packages/core/src/providers` at that tag has 106 entries, among them
  `keycloak.ts` and no Authelia file. [observed: GitHub contents API
  listing at tag `@auth/sveltekit@1.11.3`, filtered for authelia, oidc and
  keycloak]
- "As of today, there is no built-in solution for automatic Refresh Token
  rotation"; the guide's own code keeps the `refresh_token` in the encrypted
  JWT cookie, or on the `account` row with the database strategy, and warns
  of a race when several requests refresh at once. [source: na-refresh-guide]

### oidc-client-ts

- It is a "Library to provide OpenID Connect (OIDC) and OAuth2 protocol
  support for client-side, browser-based JavaScript client applications",
  with user session and access-token management. [source: oidcts-readme]
- Protocols: authorization code with PKCE, authorization code, resource
  owner password credentials, refresh token, and silent refresh in an
  iframe. [source: oidcts-readme]
- It needs no server of its own: the browser talks to the provider found
  from the `authority` setting, "The URL of the OIDC/OAuth2 provider".
  [source: oidcts-settings]
- Its settings take `metadata` and `signingKeys` for a provider that "does
  not allow CORS" on its metadata endpoint or JWKS URI, so the library
  expects to fetch those cross-origin from the browser. [source: oidcts-settings]
  That the token and userinfo requests likewise need the provider's CORS
  headers is [unverified]; a browser test against a provider without them
  would settle it.
- `UserManager` stores the signed-in user in `window.sessionStorage` by
  default (`InMemoryWebStorage` when there is no `window`), and the
  interaction state (`stateStore`) in `window.localStorage`.
  [source: oidcts-settings]
- The stored user is a JSON string holding `id_token`, `access_token`,
  `refresh_token`, `token_type`, `scope`, `profile` and `expires_at`, so the
  tokens sit in storage that any script on the page can read.
  [source: oidcts-usermanager] (User.toStorageString)
- `automaticSilentRenew` defaults to true and starts one minute before the
  access token expires; `signinSilent` uses the refresh token when the user
  has one (unless `forceIframeAuth`), and otherwise a hidden iframe.
  [source: oidcts-settings] [source: oidcts-usermanager]
- The iframe flow works only while the provider's session cookie is
  accessible to the iframe. [source: oidcts-protocols] Browsers that block
  third-party cookies break it when the provider is on another site
  [unverified]; a browser test would settle it.
- DPoP (RFC 9449) is supported through a `dpop` setting with a required
  store; the default `IndexedDbDPoPStore` "stores the DPoP proof in
  IndexedDb", and
  `bind_authorization_code` optionally binds the authorisation code too.
  [source: oidcts-protocols]
- The authts organisation publishes `react-oidc-context` as a wrapper; it
  has no SvelteKit or Svelte wrapper. [source: gh-repos] (organisation
  repository list)

### Authelia as the provider

- Authelia registers a browser client as `public: true` with a blank
  secret; its `token_endpoint_auth_method` then defaults to `none`.
  [source: authelia]
- `enforce_pkce` defaults to `public_clients_only`, so a public client must
  use PKCE; a client's `pkce_challenge_method` may be `plain` or `S256`, and "`S256`
  is strongly recommended". [source: authelia]
- "Some [OpenID Connect 1.0] Endpoints need to allow cross-origin resource
  sharing; however, some are optional"; the optional ones are listed under
  `cors.endpoints` (authorization, pushed-authorization-request, token,
  revocation, introspection, userinfo), "It is recommended that the
  `userinfo` option is at least in this list", and any https origin is
  allowed unless `allowed_origins` is set. [source: authelia] (cors) So a
  browser client's token request gets CORS headers only when `token` is
  listed. [unverified] An empty-list run against Authelia would settle it.

## Summary by question

| Library | JS server at runtime | Database | Static SPA alone | OIDC client of a generic provider |
| --- | --- | --- | --- | --- |
| better-auth 1.7.31 | Yes, a better-auth server [source: ba-sveltekit] [source: ba-install] | Expected; stateless mode without one, "most plugins" need one [source: ba-install] | No; its Svelte client needs that server [source: ba-client] | Yes, Generic OAuth, server-side [source: ba-generic-oauth] |
| @auth/sveltekit 1.11.3 | Yes, SvelteKit's server hook [source: na-sveltekit] | Optional, JWE cookie by default [source: na-core] | No [source: kit-hooks] | Yes, `type: "oidc"` [source: na-oauth-guide] |
| Lucia, arctic, oslo | n/a, deprecated [source: lucia-readme] | n/a | n/a | arctic was an OAuth 2.0 client library, deprecated in July 2026 [source: arctic-readme] |
| oidc-client-ts 3.5.0 | No [source: oidcts-readme] | No; browser storage [source: oidcts-settings] | Yes, browser-only [source: oidcts-readme] | Yes, public client with PKCE [source: oidcts-readme] |

## Where this project departs from the subject

None yet: no library is adopted. The choice belongs to #267 and the design
page it produces.

## Not covered

- Whether `@auth/sveltekit` 1.11.3 runs on SvelteKit 3 despite its peer
  range: install and run it.
- A sign-in through better-auth's Generic OAuth, Auth.js's OIDC provider, or
  oidc-client-ts against a real Authelia: an end-to-end test.
- Cross-origin use of a better-auth server from a client on another origin
  (`trustedOrigins`, CORS): `docs/content/docs/reference/options.mdx` at the tag.
- better-auth's handling of the Authelia ID token claims it needs (`email`
  is required unless `getUserInfo` supplies it [source: ba-generic-oauth]).
- Svelte-specific community wrappers for oidc-client-ts: none is official.
