# rpg-tracker

Party notebook: a self-hosted, shared notebook for a tabletop roleplaying group, kept from the players' side of the table. Everyone in the group can add quests, places, people, lore and loot during a session, and find them again between sessions.

## Status

Nothing is released, and there is no notebook to use yet. The repository holds the design, a clickable prototype, the roadmap, and a first slice of the server and of the client: one route, one page, and the checks every later change has to pass. The first milestone builds the repository's foundation: toolchains, tests and checks, before any feature.

## Where to look

- [`docs/design/roadmap.md`](docs/design/roadmap.md): where the project is going, in what order, and what is not yet known. The [milestones](https://github.com/pvliesdonk/rpg-tracker/milestones) hold the work itself.
- [`prototype/index.html`](prototype/index.html): a clickable prototype with invented sample data. Open it in a browser at phone and tablet widths.
- [`docs/design/architecture.md`](docs/design/architecture.md): the system as built, with the server in `src/rpg_tracker/` and the client in `client/`; next to it, the [threat model](docs/design/threat-model.md) and, in [`docs/decisions/`](docs/decisions/), the decisions behind the shape.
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
make install   # install the locked dependencies of the server and the client
make check     # lint, types, the boundary checks, tests, the coverage floors, the API contract, the client build, the reference pages and the Renovate settings
make serve-api      # in one terminal
make serve-client   # in another
```

`make serve-api` serves <http://127.0.0.1:8000/api/version>. `make serve-client` serves the client's page and prints its address; it passes `/api` on to the server at `API_PROXY_TARGET` (default `http://127.0.0.1:8000`), and the page shows the server's version. `make help` lists the single checks, and [`AGENTS.md`](AGENTS.md) holds the conventions.

## Feedback and contributing

Bug reports and ideas are welcome as [issues](https://github.com/pvliesdonk/rpg-tracker/issues). Before contributing, read [`CONTRIBUTING.md`](CONTRIBUTING.md); everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md), and [`GOVERNANCE.md`](GOVERNANCE.md) says who decides. Report a vulnerability privately, as [`SECURITY.md`](SECURITY.md) says, never in a public issue.

## Licence

MIT. See [`LICENSE`](LICENSE).
