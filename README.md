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

[`compose.yaml`](compose.yaml) is the example to run it from (`docker compose up --detach`). It publishes no port on purpose: the notebook is meant to sit behind your own reverse proxy, which terminates TLS and signs people in ([threat model](docs/design/threat-model.md), T10). Put the service on your proxy's network and send the proxy to `http://notebook:8000`.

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

The notebook has no login of its own: it believes the name your proxy passes in a header, and only from your proxy's address ([Login](docs/design/login.md)). Two settings tell it how:

- `RPG_TRACKER_TRUSTED_PROXIES` (required): the address your proxy connects from, as a single address such as `172.18.0.5/32`; give the proxy a fixed address on the network it shares with the notebook. Do not trust a whole Docker network: a client reaching a published port can arrive as that network's gateway address, which the range would contain. Compose stops until it is set, and the server does not start without it.
- `RPG_TRACKER_ROOT_PATH`: the path prefix your proxy strips, such as `/tracker`, when the notebook is not at the root of its host; starts with `/` and does not end with one. The page works without it; the API's documentation page (`/api/docs`) and the server list in its description (`/api/openapi.json`), which other programs use to find the API, need it.
- `RPG_TRACKER_USER_HEADER`: the header your proxy puts the name in; default `Remote-User`. With Traefik's ForwardAuth, list that header in `authResponseHeaders`, so that Traefik removes any value a client sent itself.

Every page and API call then needs a name from the proxy; only `/api/health` answers without one. The image refuses the developer's fixed name (`RPG_TRACKER_DEV_USER`, used by `make serve-api`): the server does not start with it beside the client's build, which the image always serves, nor on an address other than loopback. To check on this machine alone that the image starts, publish the port to loopback only:

```sh
docker run --rm -e RPG_TRACKER_TRUSTED_PROXIES=127.0.0.1/32 -p 127.0.0.1:8000:8000 ghcr.io/pvliesdonk/rpg-tracker:edge
curl http://127.0.0.1:8000/api/health
```

To serve the notebook under a path on a host you already use, such as `https://example.org/tracker/`, set `RPG_TRACKER_ROOT_PATH` to the prefix (`/tracker`) and have your proxy strip it before passing a request on, and redirect the address without the trailing slash to the one with it. With Traefik, as labels on the service in a compose file (where `$$` stands for one `$`):

```yaml
traefik.http.routers.tracker.rule: Host(`example.org`) && (Path(`/tracker`) || PathPrefix(`/tracker/`))
traefik.http.routers.tracker.middlewares: <your login middleware>,tracker-slash,tracker-strip
traefik.http.middlewares.tracker-slash.redirectregex.regex: "^(https?://[^/]+/tracker)(\\?.*)?$$"
traefik.http.middlewares.tracker-slash.redirectregex.replacement: "$${1}/$${2}"
traefik.http.middlewares.tracker-strip.stripprefix.prefixes: /tracker
```

The login comes first, so that it sees the address with its prefix. Addresses inside the notebook then look like `https://example.org/tracker/#/...`; the page is only ever loaded at `/tracker/`, and an address deeper than that (`/tracker/a/b`) gets a blank page.

The container runs one server process as an unprivileged user and keeps no data yet. Never start more than one: the notebook will hold live updates in that process's memory ([decision 0003](docs/decisions/0003-single-server-process.md)).

## Feedback and contributing

Bug reports and ideas are welcome as [issues](https://github.com/pvliesdonk/rpg-tracker/issues). Before contributing, read [`CONTRIBUTING.md`](CONTRIBUTING.md); everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md), and [`GOVERNANCE.md`](GOVERNANCE.md) says who decides. Report a vulnerability privately, as [`SECURITY.md`](SECURITY.md) says, never in a public issue.

## Licence

MIT. See [`LICENSE`](LICENSE).
