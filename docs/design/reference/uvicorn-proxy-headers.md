---
type: Reference
title: uvicorn's proxy headers and the client address an application sees
description: What uvicorn's proxy_headers and forwarded_allow_ips do to the client address in the ASGI scope, their defaults on the command line and in uvicorn.run, and how to turn the rewrite off.
subject_version: "uvicorn 0.57.0"
valid_for: "uvicorn 0.x"
generated:
  by: process:researching-references
  at: 2026-12-18T20:00:00+00:00
stale_after: 2027-06-18T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T20:30:00+00:00
status: stable
sources:
  - id: uv-settings
    title: uvicorn Docs, "Settings" (section HTTP, section Configuration Methods)
    resource: https://uvicorn.dev/settings/
    accessed: 2026-12-18
  - id: uv-deployment
    title: uvicorn Docs, "Deployment" (sections Proxies and Forwarded Headers, Trust Everything, Client Port, UNIX Domain Sockets, Running programmatically)
    resource: https://uvicorn.dev/deployment/
    accessed: 2026-12-18
  - id: uv-config-src
    title: uvicorn 0.57.0 source, uvicorn/config.py
    resource: https://github.com/Kludex/uvicorn/blob/0.57.0/uvicorn/config.py
    accessed: 2026-12-18
  - id: uv-proxy-src
    title: uvicorn 0.57.0 source, uvicorn/middleware/proxy_headers.py
    resource: https://github.com/Kludex/uvicorn/blob/0.57.0/uvicorn/middleware/proxy_headers.py
    accessed: 2026-12-18
  - id: uv-main-src
    title: uvicorn 0.57.0 source, uvicorn/main.py (the CLI and uvicorn.run)
    resource: https://github.com/Kludex/uvicorn/blob/0.57.0/uvicorn/main.py
    accessed: 2026-12-18
---

# uvicorn's proxy headers and the client address an application sees

What address an ASGI application reads as `scope["client"]` when uvicorn
serves it, and what forwarding headers can do to it. Nothing in the server
reads the client address since the proxy login was removed (#283); the
command still turns the rewrite off, so that no request can set it.
Not covered: `X-Forwarded-Proto` beyond a note, `--root-path` (see
[asgi-root-path.md](asgi-root-path.md)), and other
servers than uvicorn.

## Scope

- Covers: `proxy_headers`, `forwarded_allow_ips` and `FORWARDED_ALLOW_IPS`;
  what they do to `scope["client"]`; their defaults on the command line and
  in `uvicorn.run`; turning them off.
- Does not cover: TLS, `--root-path`, Gunicorn or other ASGI servers.
- Depended on by: `src/whatshisname/api/serve.py` (`serve`, which the
  `whatshisname` command and `scripts/developer_server.py` start uvicorn with),
  `docs/design/architecture.md` § Server.

## Claims

### What the rewrite does

- With proxy headers on, uvicorn wraps the application in
  `ProxyHeadersMiddleware`, which runs before the application sees the
  request. [source: uv-config-src]
- When the connection's peer is in the trusted list, the middleware reads
  `X-Forwarded-For` and overwrites `scope["client"]` with the address it
  picks from that header, with port `0`. Repeated `X-Forwarded-For` fields
  are joined in order. [source: uv-proxy-src] [source: uv-deployment]
- The connection's own peer address is not kept anywhere in the scope after
  the overwrite: the middleware replaces the tuple in place, and the
  application cannot tell a rewritten address from a real one.
  [source: uv-proxy-src] [observed: an ASGI app returning
  `repr(scope["client"])`, served by `uvicorn echo_app:app --port 8931`
  from this project's environment, asked with
  `curl -H 'X-Forwarded-For: 10.0.0.5' 127.0.0.1:8931`: it answered
  `('10.0.0.5', 0)`]
- When the peer is not trusted, the headers are ignored and `scope["client"]`
  stays the peer. [source: uv-proxy-src]
- Behind a Unix domain socket, the client is `None`. [source: uv-deployment]
- The documentation warns that anyone can set these headers, and that
  trusting the wrong clients lets them spoof their apparent address.
  [source: uv-deployment]

### Defaults

- `--proxy-headers` is on by default, "restricted to only trusting connecting
  IPs in the `forwarded-allow-ips` configuration". [source: uv-settings]
- `--forwarded-allow-ips` defaults to `$FORWARDED_ALLOW_IPS` when set, and
  otherwise to `127.0.0.1` and `::1`; it takes addresses, networks or
  literals, and `*` trusts everything. [source: uv-settings]
  [source: uv-config-src]
- So, by default, any process that reaches uvicorn from `127.0.0.1` or `::1`
  (in a container: anything inside it; behind a local proxy: everything the
  proxy passes on) can set the address the application sees.
  [source: uv-config-src] [observed: as above]
- `uvicorn.run()` takes the same options as the command line, with the same
  defaults: `proxy_headers=True`, `forwarded_allow_ips=None` (then the
  environment variable or the loopback default). [source: uv-main-src]
  [source: uv-deployment]
- The command line reads every option from a `UVICORN_`-prefixed
  environment variable as well (Click's `auto_envvar_prefix`), so
  `UVICORN_PROXY_HEADERS` can switch the rewrite on a `uvicorn` command
  line. `uvicorn.run()` reads no such variable; it reads only
  `FORWARDED_ALLOW_IPS`, through `Config`. Options given on the command line
  or to `uvicorn.run()` take precedence over environment variables.
  [source: uv-main-src] [source: uv-config-src] [source: uv-settings]

### Turning it off

- `--no-proxy-headers` on the command line, or `proxy_headers=False` in
  `uvicorn.run()`, leaves the middleware out, and `scope["client"]` is the
  connection's peer whatever headers the request carries.
  [source: uv-config-src] [observed: the same app and request with
  `--no-proxy-headers` answered `('127.0.0.1', 39610)`]
  [pins: tests/api/test_serve.py::test_the_command_starts_uvicorn_with_proxy_headers_and_server_header_off]
- The project starts uvicorn only through `whatshisname.api.serve.serve`, which passes
  `proxy_headers=False`, so that no launch can leave the rewrite on
  (`docs/superpowers/specs/2026-12-18-proxy-login-design.md`, "What is
  decided about the how").
  [pins: tests/scripts/test_developer_server.py::test_the_script_serves_on_loopback_with_the_options_of_the_package]
