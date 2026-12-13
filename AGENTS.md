# rpg-tracker

A self-hosted, shared notebook for a tabletop roleplaying group ("Party notebook"). The server slice exists in `src/rpg_tracker/`; the client, the container image and CI do not yet.

## Roadmap

The roadmap index is `docs/design/roadmap.md`; milestones are in this repository on GitHub. Read the index before planning work, and update its argument when direction changes. A milestone is an idea, not work: start only from a feature issue that has been refined and marked ready.

## Design

- `docs/superpowers/specs/2026-12-13-repo-foundation-design.md`: the approved design for the repository's foundation (toolchains, gates, skills, practices).
- `docs/superpowers/specs/2026-12-12-party-notebook-design.md`: the product spec. Provisional: trust its intent, re-examine its detail.
- `prototype/index.html`: the visual reference for the product spec.

## Conventions

- Run `make check` before every push. `make help` lists the single gates.
- For every item you leave out of a change (a review finding, a follow-up, a known gap), either do it in that change or file an issue for it in the milestone it belongs to before you open the pull request, and write the issue number wherever the item is listed. An item listed as deferred without an issue number counts as skipped.
- Start every source file with the two header lines, in the file's comment syntax: `SPDX-FileCopyrightText: <year> Peter van Liesdonk` and `SPDX-License-Identifier: MIT`.
- Write commit subjects as Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `build:`, `ci:`, `refactor:`, `chore:`) and sign off every commit with `git commit -s`.
- Code under `src/rpg_tracker/domain/` imports the standard library and other domain modules only: no FastAPI, Pydantic or database imports.
- Silence a lint or type finding on the one line or file that needs it, with the reason in a comment beside it.

## Testing

- Fast run: `make test`. Full run: `make check` (lint, types, tests, coverage floors).
- Sizes: `small`, `medium`, `large` (strict markers). `tests/support/size_guard.py` fails a `small` test that sleeps or starts a subprocess, thread or network socket. Every test must carry a size: yes, `require_size` is on.
- Large tests: none yet; automatic marking is not adopted.
- API tests: take the `client` fixture from `tests/api/conftest.py` and mark the test `anyio`. Starlette's `TestClient` starts a thread, so a `small` test that uses it fails.
- Fakes: `tests/fakes/`, empty so far; a fake added there passes the contract suite of the implementation it stands in for.
- Shared fixtures: the `conftest.py` of the directory whose tests use them.
- Order and warnings: random order on (reproduce a run with `--randomly-seed=N`, from the run's first lines); warnings are errors; none filtered.
- Timeout: 300 s per test.
- Quarantine: not adopted; no scheduled run exists yet.
- Property tests: not adopted yet.
- Coverage: 90 % of statements and 80 % of branches (`scripts/check_coverage.py`), 90 % of lines changed against `origin/main` (diff-cover). `make coverage` holds all three; `make test` alone holds none.
- CI: `.github/workflows/ci.yml` runs `make lint`, `make types` and `make coverage` on every pull request and on `main`, with `UV_LOCKED=1`: run `uv lock` after changing dependencies in `pyproject.toml`. The job `CI Success` passes only when every gate did. To add a gate, add a job that calls a `make` target and add its id to `needs` of `ci-success`.
- Test-practice plugin assets: version 1.0.0 in `tests/support/`, copied unchanged and excluded from Ruff.
- Known exceptions: none.

Load the `writing-tests` skill before writing or changing a test.
