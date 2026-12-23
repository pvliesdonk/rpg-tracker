---
type: Reference
title: "Access tokens for programs: grants, introspection, audience and presentation, with Authelia as the login service"
description: How a program gets an access token that names a person or itself, what Authelia's introspection endpoint demands and answers, how audience restriction works, how a token is presented and refused, what the MCP authorization specification expects, and what the sources say about CSRF and bearer tokens.
subject_version: "Authelia v4.39.28 with authelia/oauth2-provider v0.3.2; MCP specification 2026-07-28; RFCs as published on 2026-12-22"
valid_for: "Authelia 4.39.x; MCP specification 2026-07-28; the RFCs until updated or obsoleted"
generated:
  by: process:researching-references
  at: 2026-12-22T21:16:00+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T21:40:00+01:00
status: stable
sources:
  - id: rfc6750
    title: "RFC 6750, The OAuth 2.0 Authorization Framework: Bearer Token Usage (October 2012, Proposed Standard)"
    resource: https://www.rfc-editor.org/rfc/rfc6750.txt
    accessed: 2026-12-22
  - id: oidc-core
    title: "OpenID Connect Core 1.0 incorporating errata set 2"
    resource: https://openid.net/specs/openid-connect-core-1_0.html
    accessed: 2026-12-23
  - id: rfc7662
    title: "RFC 7662, OAuth 2.0 Token Introspection (October 2015, Proposed Standard)"
    resource: https://www.rfc-editor.org/rfc/rfc7662.txt
    accessed: 2026-12-22
  - id: rfc8252
    title: "RFC 8252, OAuth 2.0 for Native Apps (October 2017, BCP 212)"
    resource: https://www.rfc-editor.org/rfc/rfc8252.txt
    accessed: 2026-12-22
  - id: rfc8628
    title: "RFC 8628, OAuth 2.0 Device Authorization Grant (August 2019, Proposed Standard)"
    resource: https://www.rfc-editor.org/rfc/rfc8628.txt
    accessed: 2026-12-22
  - id: rfc8707
    title: "RFC 8707, Resource Indicators for OAuth 2.0 (February 2020, Proposed Standard)"
    resource: https://www.rfc-editor.org/rfc/rfc8707.txt
    accessed: 2026-12-22
  - id: rfc9068
    title: "RFC 9068, JWT Profile for OAuth 2.0 Access Tokens (October 2021, Proposed Standard)"
    resource: https://www.rfc-editor.org/rfc/rfc9068.txt
    accessed: 2026-12-22
  - id: rfc9110
    title: "RFC 9110, HTTP Semantics (June 2022, Internet Standard)"
    resource: https://www.rfc-editor.org/rfc/rfc9110.txt
    accessed: 2026-12-22
  - id: rfc9700
    title: "RFC 9700, Best Current Practice for OAuth 2.0 Security (January 2025, BCP 240)"
    resource: https://www.rfc-editor.org/rfc/rfc9700.txt
    accessed: 2026-12-22
  - id: rfc9728
    title: "RFC 9728, OAuth 2.0 Protected Resource Metadata (April 2025, Proposed Standard)"
    resource: https://www.rfc-editor.org/rfc/rfc9728.txt
    accessed: 2026-12-22
  - id: rfc10017
    title: "RFC 10017, OAuth 2.0 for Browser-Based Applications (August 2026, BCP 212)"
    resource: https://www.rfc-editor.org/rfc/rfc10017.txt
    accessed: 2026-12-22
  - id: au-clients
    title: "Authelia v4.39.28 docs, OpenID Connect 1.0 clients"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/docs/content/configuration/identity-providers/openid-connect/clients.md
    accessed: 2026-12-22
  - id: au-intro
    title: "Authelia v4.39.28 docs, OpenID Connect 1.0 integration introduction (specification support tables)"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/docs/content/integration/openid-connect/introduction.md
    accessed: 2026-12-22
  - id: au-claims
    title: "Authelia v4.39.28 docs, OpenID Connect 1.0 claims (offline_access)"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/docs/content/integration/openid-connect/openid-connect-1.0-claims.md
    accessed: 2026-12-22
  - id: au-faq
    title: "Authelia v4.39.28 docs, OpenID Connect 1.0 frequently asked questions"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/docs/content/integration/openid-connect/frequently-asked-questions.md
    accessed: 2026-12-22
  - id: au-limits
    title: "Authelia v4.39.28 docs, server endpoint rate limits"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/docs/content/configuration/miscellaneous/server-endpoint-rate-limits.md
    accessed: 2026-12-22
  - id: au-config
    title: "Authelia v4.39.28 source, internal/oidc/config.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/oidc/config.go
    accessed: 2026-12-22
  - id: au-session
    title: "Authelia v4.39.28 source, internal/oidc/session.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/oidc/session.go
    accessed: 2026-12-22
  - id: au-util
    title: "Authelia v4.39.28 source, internal/oidc/util.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/oidc/util.go
    accessed: 2026-12-22
  - id: au-discovery
    title: "Authelia v4.39.28 source, internal/oidc/discovery.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/oidc/discovery.go
    accessed: 2026-12-22
  - id: au-introspect
    title: "Authelia v4.39.28 source, handler_oauth2_introspection.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/handlers/handler_oauth2_introspection.go
    accessed: 2026-12-22
  - id: au-device
    title: "Authelia v4.39.28 source, handler_oauth2_device_authorization.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/handlers/handler_oauth2_device_authorization.go
    accessed: 2026-12-22
  - id: au-consent
    title: "Authelia v4.39.28 source, handler_oauth2_consent.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/handlers/handler_oauth2_consent.go
    accessed: 2026-12-22
  - id: au-ctx
    title: "Authelia v4.39.28 source, internal/middlewares/authelia_context.go (IssuerURL, L584-617)"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/middlewares/authelia_context.go
    accessed: 2026-12-22
  - id: au-ratelimit
    title: "Authelia v4.39.28 source, internal/middlewares/rate_limiting.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/middlewares/rate_limiting.go
    accessed: 2026-12-22
  - id: au-schema
    title: "Authelia v4.39.28 source, internal/configuration/schema/server.go (L223-230)"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/configuration/schema/server.go
    accessed: 2026-12-22
  - id: au-validator
    title: "Authelia v4.39.28 source, configuration validator identity_providers.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/configuration/validator/identity_providers.go
    accessed: 2026-12-22
  - id: au-suite
    title: "Authelia v4.39.28 source, OIDC integration suite configuration"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/suites/OIDC/configuration.yml
    accessed: 2026-12-22
  - id: au-server-validator
    title: "Authelia v4.39.28 source, configuration validator server.go"
    resource: https://github.com/authelia/authelia/blob/v4.39.28/internal/configuration/validator/server.go
    accessed: 2026-12-22
  - id: o2-authorize
    title: "authelia/oauth2-provider v0.3.2, authorize_request_handler.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/authorize_request_handler.go
    accessed: 2026-12-22
  - id: o2-redirect
    title: "authelia/oauth2-provider v0.3.2, IsRedirectURISecure"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/uri.go
    accessed: 2026-12-22
  - id: o2-introspect
    title: "authelia/oauth2-provider v0.3.2, introspection_request_handler.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/introspection_request_handler.go
    accessed: 2026-12-22
  - id: o2-answer
    title: "authelia/oauth2-provider v0.3.2, introspection_response_writer.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/introspection_response_writer.go
    accessed: 2026-12-22
  - id: o2-core
    title: "authelia/oauth2-provider v0.3.2, handler/oauth2/introspector.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/handler/oauth2/introspector.go
    accessed: 2026-12-22
  - id: o2-bearer
    title: "authelia/oauth2-provider v0.3.2, bearer_authorization.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/bearer_authorization.go
    accessed: 2026-12-22
  - id: o2-clientauth
    title: "authelia/oauth2-provider v0.3.2, client_authentication.go and its test"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/client_authentication.go
    accessed: 2026-12-22
  - id: o2-uri
    title: "authelia/oauth2-provider v0.3.2, uri.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/uri.go
    accessed: 2026-12-22
  - id: o2-audience
    title: "authelia/oauth2-provider v0.3.2, strategy_audience.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/strategy_audience.go
    accessed: 2026-12-22
  - id: o2-resource
    title: "authelia/oauth2-provider v0.3.2, strategy_resource.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/strategy_resource.go
    accessed: 2026-12-22
  - id: o2-device
    title: "authelia/oauth2-provider v0.3.2, rfc8628_device_authorize_request_handler.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/rfc8628_device_authorize_request_handler.go
    accessed: 2026-12-22
  - id: o2-code
    title: "authelia/oauth2-provider v0.3.2, handler/oauth2/flow_generic_code_token.go"
    resource: https://github.com/authelia/oauth2-provider/blob/v0.3.2/handler/oauth2/flow_generic_code_token.go
    accessed: 2026-12-22
  - id: mcp-auth
    title: "Model Context Protocol specification 2026-07-28, Authorization"
    resource: https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/docs/specification/2026-07-28/basic/authorization/index.mdx
    accessed: 2026-12-22
  - id: mcp-reg
    title: "Model Context Protocol specification 2026-07-28, Client Registration (as at commit fb2bcf7, 21 December 2026; the release tag lacks the twelve-month term)"
    resource: https://github.com/modelcontextprotocol/modelcontextprotocol/blob/fb2bcf7ed6be7c262d60b4323690b08d08b8c1ad/docs/specification/2026-07-28/basic/authorization/client-registration.mdx
    accessed: 2026-12-22
  - id: mcp-disc
    title: "Model Context Protocol specification 2026-07-28, Authorization Server Discovery"
    resource: https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/docs/specification/2026-07-28/basic/authorization/authorization-server-discovery.mdx
    accessed: 2026-12-22
  - id: cimd
    title: "draft-ietf-oauth-client-id-metadata-document-03 (2 November 2026, active Internet-Draft)"
    resource: https://datatracker.ietf.org/doc/draft-ietf-oauth-client-id-metadata-document/
    accessed: 2026-12-22
  - id: owasp-csrf
    title: "OWASP Cross-Site Request Forgery Prevention Cheat Sheet (commit 9b44ea2)"
    resource: https://github.com/OWASP/CheatSheetSeries/blob/9b44ea2c3c0cda4ae91bfb46874151cdf60c2dd0/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.md
    accessed: 2026-12-22
  - id: fetch
    title: "WHATWG Fetch Standard (last updated 21 December 2026)"
    resource: https://fetch.spec.whatwg.org/
    accessed: 2026-12-22
---

# Access tokens for programs: grants, introspection, audience and presentation, with Authelia as the login service

How a program other than the browser's page (a script, a native app, an MCP
client) gets an access token from a login service, and how the API that
receives the token can check it. The Authelia half was read in the source of
the tagged release; no instance was run for this page, so what a claim says
Authelia does is what its code says, not something seen.

## Scope

- Covers: the grants that give a token naming a person, the client credentials grant, token introspection (RFC 7662), audience restriction, the `Authorization` header and its refusals, protected resource metadata (RFC 9728), the MCP authorization specification, and CSRF for requests with a bearer token.
- Does not cover: Authelia's settings, consent, refresh rotation and lifespans in general ([Authelia](authelia.md)); a browser page holding tokens, and the CSRF defences for a cookie ([browser app practice](browser-app-oauth-practice.md)); Python libraries ([building blocks](python-web-auth-libraries.md)); how FastAPI declares and runs the check ([FastAPI's shared checks](fastapi-shared-checks.md)).
- Depended on by: no code yet. Informs the API design of issue #391.

## Claims

### Tokens that name a person: the device grant

- A device client asks the device authorization endpoint for a `device_code` and a `user_code`; the person opens the verification page on any device, enters the code and approves; the client meanwhile polls the token endpoint. While waiting it gets `authorization_pending` or `slow_down` (add 5 seconds to the interval); `access_denied` and `expired_token` end it. [source: rfc8628] (§3.1-3.5)
- The grant's known weakness is remote phishing: an attacker starts the flow and talks the victim into entering the code. The RFC recommends telling the person they are authorizing a device and confirming that it is in their possession. [source: rfc8628] (§5.4)
- Authelia lists RFC 8628 as "Complete" and the grant as supported. [source: au-intro] (L337, L609) The client needs `urn:ietf:params:oauth:grant-type:device_code` in `grant_types`; Authelia's own test suite has such a client, with that one grant type and no redirect URI. [source: au-suite] (`device-code`)
- The scopes and the `audience` or `resource` are checked against the client's registration when the device code is requested. [source: o2-device] (L51-59)
- Consent in the device flow is always explicit. [source: au-faq] The client's authorization policy applies when the person approves. [source: au-device]
- A refresh token is issued in the device flow too, when `offline_access` (or `offline`) was granted and the client has the `refresh_token` grant type. [source: o2-code] (`canIssueRefreshToken`, L253-267) [source: au-config] (`GetRefreshTokenScopes`) Authelia's documentation says one is returned only when "the client is exchanging a[n] OAuth 2.0 Authorization Code". [source: au-claims] (offline_access) The two disagree. [unverified] Running the flow against an instance would settle it.

### Tokens that name a person: a native app with the authorization code grant

- A native app is a public client, uses the system browser and PKCE, and receives the code on a loopback address, a private-use URI scheme or a claimed `https` link. A secret shipped inside the app does not prove the client's identity. [source: rfc8252] (§6, §7, §8.4, §8.5)
- For a loopback redirect the authorization server MUST allow any port at request time; `localhost` is NOT RECOMMENDED in place of the IP literal. [source: rfc8252] (§7.3, §8.3)
- Authelia lists RFC 8252 as "Complete". [source: au-intro] (L608) In its provider the port is free only when both the registered and the requested redirect URI are `http` with the same loopback IP literal (`127.0.0.1` or `[::1]`), path and query; `http://localhost` gets no such freedom and must match exactly. [source: o2-uri] (L244-290)
- On private-use schemes the documentation and the source differ. The documentation says a redirect URI's scheme "must be one of `http` or `https`". [source: au-clients] (redirect_uris, L242) The configuration validator asks only for an absolute URI. [source: au-validator] (L1275-1300) At request time the provider's check refuses only plain `http` to a host that is not local, so it would let such a scheme through. [source: o2-redirect] (`IsRedirectURISecure`) [source: au-config] (L549-552) Whether such a redirect works end to end is [unverified]; a client with a `com.example.app:/callback` redirect against an instance would settle it.
- Authelia requires PKCE of public clients by default and advertises `S256` only, unless the operator allows `plain`. [source: au-config] (L515-518) [source: au-discovery] (L100, L289-290)

### Whose subject the token carries

- Consent, for both the authorization code and the device flow, looks the subject up by the client's sector identifier and the username. The sector is empty unless the client sets `sector_identifier_uri`. [source: au-consent] (L261, L540) [source: au-device] (L183)
- So, by default, every client gets the same `sub` for one person, and a program's token introspects with the `sub` that person's ID token carried at the web login. "This means the subject identifiers will be the same for all clients." [source: au-clients] (sector_identifier_uri) The introspection half follows from the source and was not run.
- A client with a `sector_identifier_uri` gets another `sub` for the same person; setting it later "will inevitably change the `sub` claim of all tokens". [source: au-clients] (sector_identifier_uri) A web login and a program on different sectors therefore cannot be matched on issuer and subject.
- The subject is on the token's session, Authelia's stored record of it, whatever scopes were asked, so the introspected `sub` does not depend on `openid`. Inferred from the code path. [source: au-session]

### Tokens that name the program: client credentials

- In a JWT access token issued without a person, `sub` SHOULD identify the client. [source: rfc9068] (§2.2) A resource server that cannot tell the two kinds apart may take a client for a person, so clients should not be able to choose an id that equals a person's `sub`. [source: rfc9700] (§4.15) [source: rfc9068] (§5)
- In Authelia such a token's session has an empty subject and a `ClientCredentials` mark, and `GetSubject()` falls back to the bare client id. [source: au-util] (L330-341) [source: au-session] (L84-98)
- So its introspection answer has `sub` equal to `client_id` and no `username`; no member names the grant. Client ids come from the operator's configuration, and a person's `sub` is a random UUID, so a collision takes an operator choosing one. Inferred from the source.
- A public client may not use this grant. [source: au-validator] The program therefore has to keep a secret or a key.

### Asking the introspection endpoint

- The API sends the token by `POST`, and the authorization server MUST require some form of authorization of the caller. [source: rfc7662] (§2.1, §4) A `token_type_hint` is only a hint. [source: rfc7662] (§2.1)
- Authelia accepts client authentication, or a bearer access token of the caller's own. When a bearer token is present, client authentication is not tried. [source: o2-introspect] (L149-183)
- A public client cannot authenticate there with `none`: the endpoint's strategy returns `false` from `AllowMethodNone()`, and a test asserts the refusal. [source: o2-clientauth] (L381-385; `ShouldFailBecauseIntrospectionEndpointForbidsPublicClients`) Authelia uses that strategy, and its discovery document does not offer `none` for the endpoint. [source: au-config] [source: au-discovery] The documentation still lists `none` as the public client's default. [source: au-clients] (introspection_endpoint_auth_method)
- A caller's own bearer token must differ from the one asked about, be an access token, and have the introspection URL in its audience. [source: o2-introspect] (L190-219) [source: o2-bearer] (L226-251)
- The caller is not compared with the token's client or audience: any authenticated client may ask about any token. [source: o2-introspect] (`NewIntrospectionRequest`, L97-147)
- The request must reach Authelia under the issuer the token was made with. Authelia works its issuer out from the forwarded host and protocol, which must be `https` and match a configured session cookie, and answers a mismatch with `invalid_request`. [source: au-ctx] [source: au-introspect] An API calling Authelia on an internal address must therefore still present the public host. Inferred.
- The endpoint has a rate limit per remote address (`openid_connect_introspection`). The documentation calls the limits "enabled by default". [source: au-limits] (enable) The source defines default buckets for it (30 a minute up to 100 an hour), but the validator that copies default buckets into the running configuration does so for the token and pushed-authorization endpoints and not for this one. [source: au-schema] [source: au-server-validator] (L284-297) So, read from the source, nothing is limited here until the operator configures buckets. [unverified] Sending more than 30 bad tokens in a minute to an instance would settle it.
- With buckets configured, an active answer gives its allowance back, but a full bucket refuses every call from that address, good tokens included. [source: au-introspect] (`UserValueRateLimitExempt`) [source: au-ratelimit] (L227-288) Bad tokens sent to an API could then use up the API's own allowance. Inferred.

### Which person a token names

- The issuer and subject together are "the only Claims that an RP can rely upon as a stable identifier for the End-User"; the subject is never reassigned within an issuer. [source: oidc-core] (§5.7) The text is about the ID Token. An introspection answer's `sub` is usually "a machine-readable identifier of the resource owner who authorized this token". [source: rfc7662] (§2.2)

### What a running instance publishes

- It lists the device, authorization code, client credentials and refresh token grants, PKCE with `S256` only, and the subject types `public` and `pairwise`. [observed: the discovery document of a running Authelia 4.39.26, read on 22 December 2026]
- For the introspection endpoint it lists `client_secret_basic`, `client_secret_post`, `client_secret_jwt` and `private_key_jwt`, and no `none`. [observed: the discovery document of a running Authelia 4.39.26, read on 22 December 2026]
- It names no registration endpoint and has no member about client id metadata documents. [observed: the discovery document of a running Authelia 4.39.26, read on 22 December 2026]
- What needs a registered test client and a login was not run: the subject in both flows, the audience, and how a refresh token introspects. The claims above on those rest on the source.

### What the answer says

- An inactive, unknown, expired or revoked token gives `{"active": false}` with status 200 and SHOULD give no reason. Every member but `active` is optional. [source: rfc7662] (§2.2)
- Authelia's active answer has `client_id`, `scope` (granted), `iat`, `exp`, and, where they exist, `sub`, `aud` and `username` (the login name). [source: o2-answer] (L240-275) It adds `iss` from the claims in the token's session. [source: au-session]
- A refresh token also introspects as active, whatever the hint. [source: o2-core] (`IntrospectToken`) Authelia leaves that on and has no setting for it. [source: au-config] The answer has no `token_type` or `token_use` member, so it does not say which kind it was; the provider knows both and writes neither. [source: o2-answer] (L240-280) Only the token's own prefix does (`authelia_at_` or `authelia_rt_`, see [Authelia](authelia.md)).
- The answer MAY be cached, at the cost of a window in which a revoked token still works; it MUST NOT be cached beyond `exp`. The RFC gives no number and says sensitive environments can choose not to cache. [source: rfc7662] (§2.2, §4)

### Audience: which API a token is for

- Access tokens SHOULD be restricted to one resource server or, if that is not feasible, to a small set, and every resource server is "obliged to verify, for every request", that the token was meant for it; if not, it MUST refuse. [source: rfc9700] (§2.3)
- For a JWT access token the API MUST reject one whose `aud` does not contain an identifier it expects for itself. [source: rfc9068] (§4)
- RFC 7662 puts part of this on the authorization server: if a token can be used only at certain resource servers, it MUST determine whether the caller is one. [source: rfc7662] (§4) Authelia returns `aud` and leaves the comparison to the caller (above).
- An API that checks only `active` and `sub` on Authelia therefore accepts a token that person gave to any other application registered there. Inferred from the two claims above.
- A client names the API with `resource`, an absolute URI without a fragment, in the authorization and token requests. [source: rfc8707] (§2) A refused target is `invalid_target`. [source: rfc8707] (§2)
- In Authelia a client's `audience` list says what it may ask for. `audience` is matched as an exact string; `resource` matches an entry with the same scheme and host whose path is equal to it or above it. [source: au-clients] (audience) [source: o2-audience] [source: o2-resource] (L73-79)
- By default (`requested_audience_mode: explicit`) a token whose client asked for no audience has none, and its answer has no `aud`. With `implicit` such a client gets its whole list. [source: au-clients] (requested_audience_mode) [source: o2-audience] (L87-111) So under `implicit` a program that never sends the parameter still gets a token with an audience.
- Scopes Authelia does not know are accepted in a client's configuration with a warning. [source: au-validator] (`validateOIDCClientScopes`) A request for a scope outside the client's list is refused. [source: o2-authorize] (`validateScope`, L549-565) So an API can have scopes of its own.

### Presenting a token, and refusing one

- The token goes in `Authorization: Bearer`. The other methods are in [browser app practice](browser-app-oauth-practice.md).
- A 401 MUST carry `WWW-Authenticate` with at least one challenge. [source: rfc9110] (§15.5.2) A protected resource that got no usable token MUST send the `Bearer` scheme with at least one parameter. [source: rfc6750] (§3)
- With no credentials at all, the answer SHOULD NOT include an error code. [source: rfc6750] (§3.1)

| Case | Status | `error` |
| --- | --- | --- |
| No credentials | 401 | none |
| Malformed request, or the token sent in two ways | 400 | `invalid_request` |
| Expired, revoked, malformed or otherwise invalid | 401 | `invalid_token` |
| Valid, but not enough privilege | 403 | `insufficient_scope`, optionally with `scope` |

[source: rfc6750] (§3.1, where each status is a SHOULD)

### Protected resource metadata (RFC 9728)

- An API can publish a JSON document naming itself (`resource`, required) and its `authorization_servers`. The URL is made by putting `/.well-known/oauth-protected-resource` between the host and the path of the resource identifier. [source: rfc9728] (§2, §3)
- For an API at `https://example.com/tracker/api` the document is therefore at `https://example.com/.well-known/oauth-protected-resource/tracker/api`, outside the prefix, where a proxy that forwards only `/tracker` does not send it. Inferred from §3.1's construction.
- A 401 may instead name the document in `resource_metadata`; then `resource` MUST be identical to the URL the client called, or the client MUST NOT use the document. [source: rfc9728] (§3.3, §5.1)
- Authelia lists RFC 9728 as "None". [source: au-intro] (L623) The document is the API's to serve, not the login service's.

### What MCP asks of a server and its login service

- The current specification is 2026-07-28. Authorization is optional; servers on HTTP SHOULD follow it and servers on stdio SHOULD NOT. [source: mcp-auth]
- The MCP server is a resource server. It MUST serve RFC 9728 metadata, MUST check that a token was issued for it, and MUST NOT accept or pass on any other. Its first 401 SHOULD name the needed `scope`. An invalid or expired token gets 401; too little scope SHOULD get 403 with `insufficient_scope`. [source: mcp-auth]
- It MUST make the metadata findable by `resource_metadata` in the 401 or at the well-known URI. [source: mcp-disc]
- Clients MUST send `resource` in both requests, whether or not the authorization server supports it, and MUST send the token in the `Authorization` header of every request. [source: mcp-auth]
- A client gets its id, in order of preference, from pre-registration, a Client ID Metadata Document, or Dynamic Client Registration (deprecated as of this version, kept for at least twelve months), or asks the person. Authorization servers SHOULD support the second and MAY support the third. [source: mcp-reg] The second is still an Internet-Draft. [source: cimd]
- Authelia serves neither of the last two. Its registration surface is "deliberately inert", because it "registers clients from its configuration". [source: au-config] (L1166-1168) No mention of client id metadata documents was found in the source or documentation of either tag. [observed: `grep -ri client_id_metadata` over both checkouts, 22 December 2026] So an MCP client can use Authelia only with a client id the operator registered. Clients SHOULD support such static credentials; a form where the person enters them is one of the two ways named, building them in is the other. [source: mcp-reg] (Pre-registration)
- Authelia meets the other expectations read here: `S256` in `code_challenge_methods_supported`, `iss` in the authorization response, both discovery documents, and `resource`. [source: au-discovery] [source: au-intro] (L617)

### Bearer tokens and CSRF

- CSRF works because "browser requests automatically include all cookies". [source: owasp-csrf] (Introduction)
- For a backend that hands tokens to a page, "these CSRF defenses only apply to the endpoint or endpoints where the application can obtain its access tokens", which are the ones that rely on the cookie. [source: rfc10017] (§6.2.3.3) RFC 6750 asks for CSRF precautions only where a bearer token is stored in a cookie. [source: rfc6750] (§5.3)
- `Authorization` is not a CORS-safelisted header, so a page on another origin that sets it triggers a preflight the server has to approve. [source: fetch] (CORS-safelisted request-header)
- So a request authenticated only by a bearer token in that header needs no CSRF defence of its own. Inferred from the three claims above; no source read says it in one sentence.
- No source read covers a request that carries both a login cookie and a bearer token. [unverified] Searched: the OWASP sheet and RFCs 6750, 9700 and 10017. What follows from the mechanism is that a defence skipped because an `Authorization` header is present is safe only if the cookie is then not used to identify the request.

## Where this project departs from the subject

Nothing is built for programs yet. Two behaviours of [the login](../login.md) as built meet these rules:

- The 401 of `RequireLogin` (`src/whatshisname/api/login.py`) carries no `WWW-Authenticate`, which RFC 9110 requires.
- `RefuseForgedRequests` (`src/whatshisname/api/forgery.py`) asks every unsafe request for `X-Requested-With`, so a program would have to send it too.

## Not covered

- Any run against an Authelia instance. A device-flow token, a client-credentials token and a refresh token, each introspected by a confidential client, would confirm the answers above.
- Whether other login services compare the caller with the token's audience.
- Revocation (RFC 7009), sender-constrained tokens (DPoP, mutual TLS), and signed or encrypted introspection answers.
- The deployment's own Authelia configuration.
