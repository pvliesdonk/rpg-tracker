---
type: Reference
title: Authelia as the login behind Traefik's ForwardAuth
description: Authelia's forward-auth endpoint for Traefik, the headers it passes on, which address it judges a request by, and how its access-control rules are matched, for the deployment example.
subject_version: "Authelia v4.39.26"
valid_for: "Authelia 4.x"
generated:
  by: process:researching-references
  at: 2026-12-18T20:10:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T20:25:00+00:00
status: stable
sources:
  - id: au-traefik
    title: 'Authelia docs v4.39.26, "Traefik" (integration/proxies/traefik.md)'
    resource: https://github.com/authelia/authelia/blob/v4.39.26/docs/content/integration/proxies/traefik.md
    accessed: 2026-12-18
  - id: au-access-control
    title: 'Authelia docs v4.39.26, "Access Control" (configuration/security/access-control.md)'
    resource: https://github.com/authelia/authelia/blob/v4.39.26/docs/content/configuration/security/access-control.md
    accessed: 2026-12-18
  - id: au-proxy-authz
    title: 'Authelia docs v4.39.26, "Proxy Authorization" (reference/guides/proxy-authorization.md)'
    resource: https://github.com/authelia/authelia/blob/v4.39.26/docs/content/reference/guides/proxy-authorization.md
    accessed: 2026-12-18
  - id: au-trusted-header
    title: 'Authelia docs v4.39.26, "Trusted Header SSO: Introduction"'
    resource: https://github.com/authelia/authelia/blob/v4.39.26/docs/content/integration/trusted-header-sso/introduction.md
    accessed: 2026-12-18
---

# Authelia as the login behind Traefik's ForwardAuth

The deployment example (#245) names Authelia as the login service behind
Traefik's ForwardAuth, as on the owner's host. This page records what the
example relies on from Authelia; Traefik's side is
[Traefik's ForwardAuth middleware](traefik-forward-auth.md). Not covered:
Authelia's own setup (storage, sessions, second factors, its inactivity
timer), OpenID Connect, and how a browser's API call sees an expired login;
those are in [Authelia 4.39](authelia.md) and
[what a browser app sees when its login ends](browser-login-failure-modes.md).

## Scope

- Covers: the forward-auth endpoint and the middleware labels Authelia
  documents for Traefik; the `Remote-*` headers; which address a rule is
  matched against; rule order, `resources`, policies and the default.
- Depended on by: `README.md`, "Behind Traefik and Authelia";
  `docs/design/login.md`, What the proxy must do; threat model T3 and T10.

## Claims

### The endpoint and the labels

- Traefik's ForwardAuth middleware is pointed at
  `http://authelia:9091/api/authz/forward-auth`, the `forward-auth`
  endpoint whose implementation is `ForwardAuth`. [source: au-traefik] [source: au-proxy-authz]
  The owner's host uses exactly that address. [observed: the labels of the running Authelia container, `docker inspect`, 18 December 2026]
- Authelia's example sets `trustForwardHeader: 'true'` and
  `authResponseHeaders: 'Remote-User,Remote-Groups,Remote-Email,Remote-Name'`
  on the middleware. [source: au-traefik] Listing the header there is what
  makes Traefik drop a client's own value of it (traefik-forward-auth.md).
- The headers carry the username (`Remote-User`), the groups, the display
  name (`Remote-Name`) and the email address. [source: au-trusted-header] The
  notebook reads `Remote-User` by default.

### Which address Authelia judges

- For the ForwardAuth implementation, Authelia takes the method, scheme,
  host and path of the original request from Traefik's `X-Forwarded-*`
  headers, the path from `X-Forwarded-URI`. [source: au-proxy-authz] (ForwardAuth Metadata)
- So a rule sees the address as the browser sent it, prefix included, when
  the login middleware runs before StripPrefix. [observed: on the owner's host every `/tracker…` address was redirected to the login with the prefixed return address, 18 December 2026; traefik-forward-auth.md]
- A request that fails the cookie check is redirected to the login portal;
  one that fails a header-authorization scheme gets 401. [source: au-proxy-authz] (authn strategies)

### Rules

- Rules are tried in order and the first rule whose criteria all match is
  applied; with no match, `default_policy` applies, whose default and
  recommended value is `deny`. [source: au-access-control] (Rule Matching Concept 1, Policies, default_policy)
- So a `bypass` rule for a whole host placed before a rule for one of its
  paths wins for that path too. [source: au-access-control] (the `/api` example under Concept 1) The owner's
  first deployment showed it: with a bypass for `dnd.liesdonk.nl`, requests
  reached the notebook, which answered its own 401. [observed: 18 December 2026; traefik-forward-auth.md]
- `resources` is a list of regular expressions matched against the path
  and the query; Authelia recommends ending one with `([/?].*)?$` rather
  than `.*`, which can match unintended paths (`^/api([/?].*)?$` for
  `/api`, `/api/…` and `/api?…`). [source: au-access-control] (resources) It is
  case-sensitive. [source: au-access-control]
- `bypass` lets anyone in; `one_factor` requires at least a password;
  `two_factor` requires a second factor. A rule with a `subject` cannot be
  `bypass`. [source: au-access-control] (Policies, Concept 2)
