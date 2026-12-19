# rpg-tracker

Party notebook: a self-hosted, shared notebook for a tabletop roleplaying group, kept from the players' side of the table. Everyone in the group can add quests, places, people, lore and loot during a session, and find them again between sessions.

## Status

Nothing is released, and there is no notebook to use yet. The repository holds the design, a clickable prototype, the roadmap, and a first slice of the server and of the client: one route, one page, and the checks every later change has to pass. The first milestone builds the repository's foundation: toolchains, tests and checks, before any feature.

## Where to look

- [`docs/design/roadmap.md`](docs/design/roadmap.md): where the project is going, in what order, and what is not yet known. The [milestones](https://github.com/pvliesdonk/rpg-tracker/milestones) hold the work itself.
- [`prototype/index.html`](prototype/index.html): a clickable prototype with invented sample data. Open it in a browser at phone and tablet widths.
- [`docs/design/architecture.md`](docs/design/architecture.md): the system as built, with the server in `src/rpg_tracker/` and the client in `client/`; next to it, the [threat model](docs/design/threat-model.md) and, in [`docs/decisions/`](docs/decisions/), the decisions behind the shape.
- [`docs/contribute/`](docs/contribute/): how the project is run, starting with [where each kind of document goes](docs/contribute/where-docs-go.md), and the [OpenSSF criteria map](docs/contribute/openssf-criteria-map.md), which records how the project meets each best-practice criterion.
- [`docs/superpowers/specs/`](docs/superpowers/specs/): the product spec, which is provisional, and the approved design for the repository's foundation.

## Development

You need [uv](https://docs.astral.sh/uv/), `make`, and [Node.js](https://nodejs.org/) 26 with its npm; uv fetches the right Python.

Working with Claude Code, `.claude/settings.json` enables the plugins the repository expects. Claude Code registers their marketplaces once you trust the folder; then install each plugin it enables once per clone, one command per plugin:

```sh
claude plugin install test-practice@pvliesdonk --scope project
claude plugin install svelte@svelte --scope project
claude plugin install pyright-lsp@claude-plugins-official --scope project
```

The Python language server plugin also needs `pyright-langserver` on your `PATH` (`npm install -g pyright`, or `uv tool install pyright`).

```sh
make install   # install the locked dependencies of the server and the client, and the git hooks
make check     # lint, types, the boundary checks, tests, the coverage floors, the API contract, the client build, the reference pages, every file's copyright and licence, the Renovate settings, and each commit's sign-off
make serve-api      # in one terminal
make serve-client   # in another
```

`make serve-api` serves <http://127.0.0.1:8000/api/version> with no proxy and no login: every request is from the fixed name `dev` (`make serve-api DEV_USER=zoë` picks another). `make serve-client` serves the client's page and prints its address; it passes `/api` on to the server at `API_PROXY_TARGET` (default `http://127.0.0.1:8000`), and the page shows the server's version and who is logged in. `make check` leaves out the browser tests, which CI runs; to run them locally, `make install-browser` once, then `make test-browser`. `make help` lists the single checks, and [`AGENTS.md`](AGENTS.md) holds the conventions.

## Running the image

One image serves the API and the client's page from one origin. CI builds it, checks it, and publishes it from `main` as `ghcr.io/pvliesdonk/rpg-tracker:edge`, together with `sha-<commit>` for each build it publishes. It needs Docker with Compose.

[`compose.yaml`](compose.yaml) is the example to run it from (`docker compose up --detach`). It publishes no port on purpose: the notebook is meant to sit behind your own reverse proxy, which terminates TLS ([threat model](docs/design/threat-model.md), T10). Put the service on your proxy's network and send the proxy to `http://notebook:8000`.

To bring a newer build into use, from the directory with your compose file:

```sh
docker compose up --detach --pull always
```

To go back, set `RPG_TRACKER_IMAGE` to an earlier `ghcr.io/pvliesdonk/rpg-tracker:sha-<commit>` and run the same command. `edge` follows `main`: there are no releases or version tags yet ([#11](https://github.com/pvliesdonk/rpg-tracker/milestone/11)).

To build and check the image from a checkout instead:

```sh
make image        # build rpg-tracker:local
make image-check  # start the compose example on it, check it serves the page and the API, and stop it
```

Run your own build with `RPG_TRACKER_IMAGE=rpg-tracker:local docker compose up --detach`, without `--pull always`, which would look for that tag in a registry. The published image pulls without a login: the package is public, like the repository.

The notebook logs people in one of two ways; set the settings of one, and the server does not start with neither or both ([Login](docs/design/login.md)).

**Its own login**: the notebook sends people to your OpenID Connect login service, such as Authelia, and keeps a session of its own. It has so far met only the tests' stand-in for a login service; a first run against Authelia on a phone is [#284](https://github.com/pvliesdonk/rpg-tracker/issues/284). Register the notebook there as a confidential client, with the redirect address `<public address>/api/login/callback`, and set:

- `RPG_TRACKER_OIDC_ISSUER`: the login service's issuer, exactly as its tokens carry it, such as `https://auth.example.org`. Setting it selects this login.
- `RPG_TRACKER_OIDC_CLIENT_ID` and `RPG_TRACKER_OIDC_CLIENT_SECRET`: the client id and secret you registered. Keep the secret out of the compose file, in an `.env` file beside it that only you can read.
- `RPG_TRACKER_PUBLIC_URL`: the `https` address people open, with the path prefix if there is one, such as `https://notebook.example.org` or `https://example.org/tracker`.
- `RPG_TRACKER_SESSION_IDLE_HOURS` and `RPG_TRACKER_SESSION_MAX_HOURS`: when a session ends, in hours without a request and in hours after the login; 168 (a week) and 720 (30 days) by default.

Sessions live in the server's memory: restarting the container, as an update does, logs everyone out. The session cookie covers the whole host, whatever the path prefix, so give the notebook a host of its own if anything else you do not trust runs on that host.

**Your proxy's login**: the notebook believes the name your proxy passes in a header, and only from your proxy's address. Set:

- `RPG_TRACKER_TRUSTED_PROXIES` (required): the address your proxy connects from, as a single address such as `172.18.0.5/32`; give the proxy a fixed address on the network it shares with the notebook. Do not trust a whole Docker network: a client reaching a published port can arrive as that network's gateway address, which the range would contain. Without it, or the notebook's own login, the server does not start.
- `RPG_TRACKER_USER_HEADER`: the header your proxy puts the name in; default `Remote-User`. With Traefik's ForwardAuth, list that header in `authResponseHeaders`, so that Traefik removes any value a client sent itself.

With either login, `RPG_TRACKER_ROOT_PATH` names the path prefix your proxy strips, such as `/tracker`, when the notebook is not at the root of its host; it starts with `/` and does not end with one. The page works without it; the API's documentation page (`/api/docs`) and the server list in its description (`/api/openapi.json`), which other programs use to find the API, need it.

Every page and API call then needs a login; only `/api/health`, the API's description (`/api/openapi.json`) and its page (`/api/docs`) answer without one. The description lists routes and shapes, no campaign data. The image refuses the developer's fixed name (`RPG_TRACKER_DEV_USER`, used by `make serve-api`): the server does not start with it beside the client's build, which the image always serves, nor on an address other than loopback. To check on this machine alone that the image starts, publish the port to loopback only:

```sh
docker run --rm -e RPG_TRACKER_TRUSTED_PROXIES=127.0.0.1/32 -p 127.0.0.1:8000:8000 ghcr.io/pvliesdonk/rpg-tracker:edge
curl http://127.0.0.1:8000/api/health
```

### With the notebook's own login, behind Traefik, with Authelia

Traefik ends TLS and passes requests on; it does not ask Authelia about each one. Instead, the notebook sends people to Authelia's login page and back, as an OpenID Connect client. It assumes Traefik runs, and Authelia with its OpenID Connect provider switched on, as in [Authelia's OpenID Connect guide](https://www.authelia.com/configuration/identity-providers/openid-connect/provider/). What Authelia's provider offers, with sources: [Authelia 4.39](docs/design/reference/authelia.md).

In Authelia's `configuration.yml`, register the notebook as a client. For the notebook at `https://notebook.example.org/` (under a prefix, the redirect address carries it: `https://example.org/tracker/api/login/callback`):

```yaml
identity_providers:
  oidc:
    clients:
      - client_id: rpg-tracker
        client_name: rpg-tracker
        # The client's secret; Authelia's client documentation says how to
        # store it as a digest here, and you give the notebook the secret itself.
        client_secret: '$pbkdf2-sha512$...'
        public: false
        token_endpoint_auth_method: client_secret_basic
        redirect_uris:
          - https://notebook.example.org/api/login/callback
        scopes: [openid, profile]
        grant_types: [authorization_code]
        response_types: [code]
        require_pkce: true
        pkce_challenge_method: S256
        authorization_policy: one_factor
        # Remembers consent for a week (pre_configured_consent_duration's
        # default) rather than asking at every login.
        consent_mode: pre-configured
```

Authelia matches the redirect address exactly, letter case included. The notebook identifies people by Authelia's issuer and subject, a random identifier Authelia keeps in its database: if that database is lost, everyone is a new person to the notebook, unless its identifiers were exported (`authelia storage user identifiers export`).

In the notebook's compose file, set the login and give the route no ForwardAuth middleware:

```yaml
services:
  notebook:
    environment:
      RPG_TRACKER_OIDC_ISSUER: https://auth.example.org
      RPG_TRACKER_OIDC_CLIENT_ID: rpg-tracker
      RPG_TRACKER_OIDC_CLIENT_SECRET: ${RPG_TRACKER_OIDC_CLIENT_SECRET}
      RPG_TRACKER_PUBLIC_URL: https://notebook.example.org
    networks: [proxy]
    labels:
      traefik.enable: "true"
      traefik.docker.network: proxy
      traefik.http.routers.notebook.rule: Host(`notebook.example.org`)
      traefik.http.routers.notebook.entrypoints: websecure
      traefik.http.services.notebook.loadbalancer.server.port: "8000"
networks:
  proxy:
    external: true
```

Under a path prefix, keep the `tracker-slash` and `tracker-strip` middlewares of the example below, without `authelia@docker`, and set `RPG_TRACKER_ROOT_PATH` and `RPG_TRACKER_PUBLIC_URL` with the prefix.

To switch a notebook that runs behind ForwardAuth, as in the next section, do it in one step: replace `RPG_TRACKER_TRUSTED_PROXIES` with the four settings above, take `authelia@docker` off the route's middlewares, and remove the notebook's `access_control` rule from Authelia's configuration, then `docker compose up --detach`. Who may log in to the notebook is then the client's `authorization_policy`, since Authelia's `access_control` rules do not apply to OpenID Connect. Then check from outside: `https://notebook.example.org/` sends you to Authelia's login and back, logged in by name, and `https://notebook.example.org/api/me` without a login answers 401.

### Behind Traefik and Authelia, with the proxy's login

A worked example of the one setup the notebook's trust in its proxy is safe in ([threat model](docs/design/threat-model.md), T3 and T10): Traefik ends TLS, asks [Authelia](https://www.authelia.com/) whether the person is logged in, and passes their name on; the notebook publishes no port and believes the name only from Traefik's address. It assumes Traefik and Authelia already run, with Authelia's ForwardAuth middleware declared as in [Authelia's Traefik guide](https://www.authelia.com/integration/proxies/traefik/), here called `authelia@docker`. What each piece does, with sources: [Authelia as the login](docs/design/reference/authelia-forward-auth.md) and [Traefik's ForwardAuth](docs/design/reference/traefik-forward-auth.md).

Give Traefik a fixed address on the network it shares with the notebook, and trust that address alone. In the compose file that runs Traefik:

```yaml
services:
  traefik:
    networks:
      proxy:
        ipv4_address: 172.30.0.2
networks:
  proxy:
    name: proxy
    ipam:
      config:
        - subnet: 172.30.0.0/24
```

Authelia's middleware must list `Remote-User` in `authResponseHeaders`, as Authelia's guide does: Traefik then removes any `Remote-User` a client sent and passes on only Authelia's.

In the notebook's compose file, add the network, the setting and the labels to the service of [`compose.yaml`](compose.yaml); to serve it at the root of its own host, `https://notebook.example.org/`:

```yaml
services:
  notebook:
    environment:
      RPG_TRACKER_TRUSTED_PROXIES: 172.30.0.2/32
    networks: [proxy]
    labels:
      traefik.enable: "true"
      traefik.docker.network: proxy
      traefik.http.routers.notebook.rule: Host(`notebook.example.org`)
      traefik.http.routers.notebook.entrypoints: websecure
      traefik.http.routers.notebook.middlewares: authelia@docker
      traefik.http.services.notebook.loadbalancer.server.port: "8000"
networks:
  proxy:
    external: true
```

To serve it under a path on a host you already use, `https://example.org/tracker/`, set `RPG_TRACKER_ROOT_PATH` to the prefix, strip the prefix after the login, and redirect the address without the trailing slash to the one with it (in a compose file, `$$` stands for one `$`):

```yaml
    environment:
      RPG_TRACKER_TRUSTED_PROXIES: 172.30.0.2/32
      RPG_TRACKER_ROOT_PATH: /tracker
    labels:
      traefik.enable: "true"
      traefik.docker.network: proxy
      traefik.http.routers.tracker.rule: Host(`example.org`) && (Path(`/tracker`) || PathPrefix(`/tracker/`))
      traefik.http.routers.tracker.entrypoints: websecure
      traefik.http.routers.tracker.middlewares: authelia@docker,tracker-slash,tracker-strip
      traefik.http.middlewares.tracker-slash.redirectregex.regex: "^(https?://[^/]+/tracker)(\\?.*)?$$"
      traefik.http.middlewares.tracker-slash.redirectregex.replacement: "$${1}/$${2}"
      traefik.http.middlewares.tracker-strip.stripprefix.prefixes: /tracker
      traefik.http.services.tracker.loadbalancer.server.port: "8000"
```

The login comes first, so that Authelia judges the address with its prefix. Addresses inside the notebook then look like `https://example.org/tracker/#/...`; the page is only ever loaded at `/tracker/`, and an address deeper than that (`/tracker/a/b`) gets a blank page.

In Authelia's `configuration.yml`, let in only people who have logged in, and deny everything no rule names. Authelia applies the first rule that matches, so put the notebook's rule before any rule that lets the same host through, such as a `bypass` for the rest of `example.org`; otherwise that rule wins and the notebook answers everyone with its own 401:

```yaml
access_control:
  default_policy: deny
  rules:
    - domain: example.org
      resources:
        - '^/tracker([/?].*)?$'
      policy: one_factor
    # Any rule for the rest of example.org comes after.
```

For the notebook at the root of its own host, the rule is `domain: notebook.example.org` without `resources`. Then check from outside: `https://example.org/tracker/` sends you to Authelia's login and back, and a request carrying its own `Remote-User` header but no login gets the same redirect.

Behind this rule the API's description and its page still ask for Authelia's login, since the rule covers the whole notebook; the notebook's own login, above, has no such rule in front.

The container runs one server process as an unprivileged user and keeps no data yet. Never start more than one: the notebook will hold live updates in that process's memory ([decision 0003](docs/decisions/0003-single-server-process.md)).

## Feedback and contributing

Bug reports and ideas are welcome as [issues](https://github.com/pvliesdonk/rpg-tracker/issues). Before contributing, read [`CONTRIBUTING.md`](CONTRIBUTING.md); everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md), and [`GOVERNANCE.md`](GOVERNANCE.md) says who decides. Report a vulnerability privately, as [`SECURITY.md`](SECURITY.md) says, never in a public issue.

## Licence

MIT. See [`LICENSE`](LICENSE).
