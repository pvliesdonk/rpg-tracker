# rpg-tracker

Party notebook: a self-hosted, shared notebook for a tabletop roleplaying group, kept from the players' side of the table. Everyone in the group can add quests, places, people, lore and loot during a session, and find them again between sessions.

## Status

Nothing is released, and there is no notebook to use yet. The repository holds the design, a clickable prototype, the roadmap, and the first slice of the server: one route, and the checks every later change has to pass. The first milestone builds the repository's foundation: toolchains, tests and checks, before any feature.

## Where to look

- [`docs/design/roadmap.md`](docs/design/roadmap.md): where the project is going, in what order, and what is not yet known. The [milestones](https://github.com/pvliesdonk/rpg-tracker/milestones) hold the work itself.
- [`prototype/index.html`](prototype/index.html): a clickable prototype with invented sample data. Open it in a browser at phone and tablet widths.
- [`docs/superpowers/specs/`](docs/superpowers/specs/): the product spec, which is provisional, and the approved design for the repository's foundation.

## Development

You need [uv](https://docs.astral.sh/uv/) and `make`; uv fetches the right Python.

```sh
make install   # install the locked dependencies
make check     # lint, types, tests and the coverage floors
uv run uvicorn rpg_tracker.api.app:create_app --factory
```

The last command serves <http://127.0.0.1:8000/api/version>. `make help` lists the single checks, and [`AGENTS.md`](AGENTS.md) holds the conventions.

## Feedback and contributing

Bug reports and ideas are welcome as [issues](https://github.com/pvliesdonk/rpg-tracker/issues). A contribution guide and a security policy are being written ([#34](https://github.com/pvliesdonk/rpg-tracker/issues/34)).

## Licence

MIT. See [`LICENSE`](LICENSE).
