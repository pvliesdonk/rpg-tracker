# The server knows who is asking (#241): design

Status: draft for the owner's approval, 18 December 2026. Issue: [#241](https://github.com/pvliesdonk/rpg-tracker/issues/241), milestone Running at home.

## Intent

Running at home's acceptance asks that each member "is recognised by name" and that "a request that did not come through the proxy is refused". Today the server answers anyone who reaches it and has no idea who is asking (`docs/design/threat-model.md`, T1 and T3). Every later milestone that records who wrote something needs the server to know the person behind a request.

The owner runs Traefik with forward-auth in front of the app. The proxy logs people in and passes the person's name on in a request header. The server believes that header only when the request arrived directly from the proxy.

## Goals

- For every request, the server knows the name the proxy gave for the logged-in person.
- A request that did not arrive directly from a configured proxy address, or that arrived without the name header, is refused. This covers the API, the API description, `/api/docs` and the client's page and files.
- One bare health answer responds without a login. It says that the server is up and nothing else.
- The client can ask the API who the current person is.
- A server started without the proxy's addresses configured does not start.

## Non-goals

- Storing anything. No database, no user records, no roster; the name is the proxy's (owner, 18 December 2026).
- Showing the name on the page: #243.
- Running locally without a proxy (a `dev` mode): #244. Until it lands, a plain local run needs the proxy settings and a name header.
- An HTTP basic mode. The spec names one; nothing in the acceptance asks for it (roadmap, Running at home).
- The proxy's side of the deployment example: #245.
- Whether `/api/docs` is served at all: #42. This work only puts it behind the login like everything else.
- A login screen, sessions or tokens of the app's own.

## Anti-goals

This fails, even if the tests pass, if:

- a name header is believed from anything but a configured proxy address, including through an address the server was told by a forwarding header rather than the connection itself;
- the server can run open because a setting was left out;
- the server answers a request under `/api` with a redirect (a redirect there is reserved for what an expired login looks like to the client; `docs/design/threat-model.md`, design rules);
- the health answer leaks anything beyond "up" (version, name, configuration).

## Constraints

- Decided by the owner on 18 December 2026: without a login only a bare health answer responds; a server without the proxy addresses configured refuses to start; the name is the proxy's and nothing is stored; the approach is Starlette's authentication layer (Approaches, below).
- Product spec, section 10, provisional: a configurable header name (default `Remote-User`), trusted proxy address ranges, believed only from those; refused without the header; auth behind one small interface that leaves room for other modes (OIDC later, `dev` in #244).
- Under `/api`, every answer is JSON, refusals included, and never a redirect.
- Domain code imports no framework (`make boundary-server`); the login is web-layer code.
- One server process (decision 0003); nothing here may assume more.
- The API contract between server and client is enforced (`make contract`); a new route regenerates the client's types. The `changing-the-api` skill applies.

## Approaches

**A. One gate of our own in front of everything.** A pure ASGI layer, like `ClientCacheControl` in `client_files.py`, that checks the connection's address and the header, refuses on failure, and puts the name on the request. One place decides, and refusal is the default. Costs: a pattern of our own where the framework has one.

**B. Starlette's authentication layer (chosen).** `AuthenticationMiddleware` with an authentication backend per mode. The header mode is one backend; #244's `dev` mode and a later OIDC mode are others. The backend attaches the person to the request. Because the framework marks a request without credentials as anonymous rather than refusing it, a second, small layer refuses anonymous requests, with the health answer as its one exception.

**C. A check on each API route** (a FastAPI dependency). Rejected: it cannot refuse the client's page and files, which `app.frontend()` serves outside any route.

The owner chose B: "the cleaner approach here, without inventing something new altogether".

## What is decided about the how

- Starlette's `AuthenticationMiddleware` with a backend for the header mode. The backend reads the configured header only when the connection's own peer address lies in a configured range; otherwise the request carries no credentials.
- A refusal layer in front of the application refuses every anonymous request except the health answer, with 401: a JSON body under `/api`, and outside `/api` a plain answer that no browser or proxy caches.
- Configuration comes from environment variables, like `RPG_TRACKER_CLIENT_DIR` today: the trusted proxy ranges (required; the server does not start without them, and says which setting is missing) and the header name (default `Remote-User`).
- A new health route under `/api` answers without a login and says nothing but that the server is up. The image's `HEALTHCHECK` and `make image-check` use it instead of `/api/version`.
- A new API route returns the current person's name, for #243.
- The browser tests run the server with 127.0.0.1 as its proxy range and send a name header the way the proxy would.
- *Agent's call, from the owner's "refuse":* `compose.yaml` ships without a proxy range and fails closed: compose itself stops with a message naming the setting until the operator gives one. No guessed Docker range is shipped, since any container on such a range could send the header (T10 in another form). `make image-check` supplies 127.0.0.1, the address it and the image's health check ask from inside the container. A working range for the owner's proxy comes with the proxy's side of the example, #245.
- *Agent's call, pending research item 1:* if uvicorn's rewrite of the client address cannot be told apart from the connection's own peer inside the application, the server gets an entry point of its own that starts uvicorn with proxy headers off, and the image, the browser tests and README use it as the only supported way to start. A medium test against a real uvicorn socket then checks that a forwarding header cannot claim a trusted address; the in-process test cannot see uvicorn's rewrite.

## Research before building

Each of these decides whether the check is sound, and none has a reference page. They are written up with the `researching-references` skill as `docs/design/reference/` pages before the login lands:

1. **uvicorn's proxy headers.** By default uvicorn rewrites the client address from `X-Forwarded-For` when the connection comes from `127.0.0.1` (`forwarded_allow_ips`). Which address does the application then see, and how is the connection's own peer address kept or read? `[unverified]`
2. **Traefik forward-auth.** Does `authResponseHeaders` overwrite, or remove, a header of that name that the client sent itself, including when the login service's answer lacks it? If the client's own header can survive, the design has a hole the proxy example (#245) must close. `[unverified]`
3. **Starlette's authentication layer.** What it does with an anonymous request, with a backend that raises, and with non-HTTP scopes (lifespan; WebSockets later for live updates).

## Delivery

Two pull requests, in order (the `stacking-prs` skill if they overlap):

1. **The bare health answer.** The route, the image's health check and `make image-check` switched to it. Behaviour of its own, small.
2. **The login.** The reference pages, the authentication backend, the refusal layer, the settings and start-up check, the "who is asking" route with the regenerated client types, the browser-test and compose changes, and the docs.

## Tests

API tests (small, in-process) cover at least: a request from a trusted address with the header gets its name back; from a trusted address without the header, 401; from an untrusted address with the header, 401; a request whose `X-Forwarded-For` claims a trusted address from an untrusted peer, 401; the health answer without anything, 200 and nothing else; the page and `/api/openapi.json` without a login, 401; a refusal under `/api` is JSON and not a redirect; the server refuses to start without the ranges. The `writing-tests` skill sets their level and size. The browser tests keep passing through the proxy-like setup above.

## Docs

- `docs/design/`: a page of its own for the login, linked from `architecture.md`, describing it as built; `architecture.md`'s "no login" lines updated.
- `docs/design/threat-model.md`: T1, T3 and trust boundary 2 move from *intended* to built, re-examined rather than copied (the page promises that look at this point); a new asset or boundary if the research shows one.
- `README.md`: the settings a deployment now needs, and the quick look's changed behaviour.

## Left to the builder

Names of modules, classes, routes and environment variables; the health route's path and exact body; the shape of the "who is asking" answer; the 401 body; how the settings are parsed and validated; whether the refusal layer is a middleware class or a function; test file layout.
