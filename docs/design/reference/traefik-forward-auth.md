---
type: Reference
title: Traefik's ForwardAuth middleware and the headers it passes on
description: How Traefik's ForwardAuth copies identity headers from the login service onto the forwarded request, what happens to a header of the same name the client sent, and what it does with X-Forwarded headers.
subject_version: "Traefik v3.8.3"
valid_for: "Traefik v3.x"
generated:
  by: process:researching-references
  at: 2026-12-18T21:00:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T21:15:00+00:00
status: stable
sources:
  - id: tr-fa-doc
    title: Traefik Docs, "ForwardAuth" (routing configuration reference, v3.8)
    resource: https://doc.traefik.io/traefik/reference/routing-configuration/http/middlewares/forwardauth/
    accessed: 2026-12-18
  - id: tr-fa-src
    title: Traefik v3.8.3 source, pkg/middlewares/auth/forward.go
    resource: https://github.com/traefik/traefik/blob/v3.8.3/pkg/middlewares/auth/forward.go
    accessed: 2026-12-18
---

# Traefik's ForwardAuth middleware and the headers it passes on

What reaches the notebook from Traefik's ForwardAuth, as the server's login
believes it. The server trusts the name header only from the proxy's
address; whether that header can still be one the client wrote is a
question about the proxy, answered here. Not covered: the login services
behind ForwardAuth (Authelia, Authentik and the like) and their header
names.

## Scope

- Covers: `authResponseHeaders`, `authResponseHeadersRegex`,
  `authRequestHeaders`, `trustForwardHeader`; what happens to a client-sent
  header of a listed name.
- Does not cover: the login service's own configuration, TLS, Traefik v2.
- Depended on by: `docs/design/login.md`, `docs/design/threat-model.md`
  (trust boundary 2), and the proxy's side of the deployment example
  (README, "Behind Traefik and Authelia").

## Claims

### Identity headers

- If the login service answers 2XX, the original request goes on;
  otherwise the login service's answer is returned to the client.
  [source: tr-fa-doc]
- `authResponseHeaders` lists headers "to copy from the authentication
  server response and set on forwarded request, replacing any existing
  conflicting headers". [source: tr-fa-doc]
- For every listed name, Traefik deletes the client's header of that name
  from the forwarded request first, and sets it again only if the login
  service's answer carries it. So a client cannot pass its own value of a
  listed header through, even when the login service sends none.
  The documentation is silent on that case; the source decides it.
  [source: tr-fa-src]
- Headers not listed are passed to the backend unchanged. A name header the
  app trusts must therefore be listed in `authResponseHeaders`, or a client
  can send it. [source: tr-fa-src]
- Spellings that alias a listed name (`X_Auth_User` for `X-Auth-User`) are
  not removed by ForwardAuth; the source leaves that to the entry point's
  `aliasHeadersStrategy` option. The notebook reads only the exact name
  (case-insensitive), so an alias does not reach its login; see
  [Starlette's authentication middleware](starlette-authentication.md).
  [source: tr-fa-src] [unverified] what `aliasHeadersStrategy` does by
  default; the example does not depend on it, because the notebook reads
  only the exact name. Read the entry-point documentation to verify.
- `authResponseHeadersRegex` strips every request header matching the
  regular expression, then copies matching headers from the login
  service's answer. [source: tr-fa-doc] [source: tr-fa-src]
- `authRequestHeaders` filters which request headers go to the login
  service; empty means all. [source: tr-fa-doc]

### Forwarded headers

- `trustForwardHeader` ("Trust all `X-Forwarded-*` headers") is deprecated;
  unset, Traefik warns at start and removes some `X-Forwarded-*` headers
  but forwards others untouched. The notebook ignores `X-Forwarded-For`
  entirely ([uvicorn's proxy headers](uvicorn-proxy-headers.md)), so this
  does not reach its login. [source: tr-fa-doc]

### Serving under a path prefix

- A router's `PathPrefix` matches by plain string prefix, so ``PathPrefix(`/tracker`)`` also matches `/trackerx`; the README's example matches `Path(`/tracker`)` or ``PathPrefix(`/tracker/`)``. [unverified: read by the reviewer of #262 in Traefik v3.8.3's `pkg/muxer/http/matcher.go`; to be confirmed on the owner's Traefik when the notebook is deployed under `/tracker`]
- Middlewares run in the order listed, and StripPrefix rewrites the request's path before later ones see it, so a ForwardAuth listed after it is told the stripped address in `X-Forwarded-Uri`. The README lists the login first. [unverified: same reading, `pkg/middlewares/stripprefix/strip_prefix.go` and `pkg/middlewares/auth/forward.go`; same confirmation]
- RedirectRegex matches against the scheme, host and full request URI, query included. [unverified: same reading, `pkg/middlewares/redirect/redirect_regex.go`; same confirmation]
- The README's labels behave as intended on Traefik 3.7.13 with Authelia's ForwardAuth listed first:
  - Without a session, `/tracker`, `/tracker/`, `/tracker?x=1` and `/tracker/api/me` each redirect to the login with the full prefixed address as the return address (`rd=https://dnd.liesdonk.nl/tracker/...`). So the login runs before the strip and sees the prefix.
  - A client-sent `Remote-User` gets the same redirect.
  - `/trackerx` is not taken by the router: it gets another router's 404.
  - With the login bypassed, `/tracker` redirected to `/tracker/`, and the notebook saw `/` and `/api/me`, so the prefix was stripped.

  [observed: `curl` from the owner's host against `https://dnd.liesdonk.nl/tracker...`, before and after the owner removed an Authelia bypass for the host, 18 December 2026]

  This confirms the configuration, not the source readings above, which remain unverified.
