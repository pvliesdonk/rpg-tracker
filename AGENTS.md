# rpg-tracker

A self-hosted, shared notebook for a tabletop roleplaying group ("Party notebook"). The server slice exists in `src/rpg_tracker/` and the client slice in `client/`; the container image does not yet.

## Roadmap

The roadmap index is `docs/design/roadmap.md`; milestones are in this repository on GitHub. Read the index before planning work, and update its argument when direction changes. A milestone is an idea, not work: start only from a feature issue that has been refined and marked ready.

## Design

- `docs/superpowers/specs/2026-12-13-repo-foundation-design.md`: the approved design for the repository's foundation (toolchains, gates, skills, practices).
- `docs/superpowers/specs/2026-12-12-party-notebook-design.md`: the product spec. Provisional: trust its intent, re-examine its detail.
- `prototype/index.html`: the visual reference for the product spec.
- `docs/design/reference/`: how things outside this repository behave, checked by `make references`. Load the `researching-references` skill before relying on such a behaviour or writing a page there.
- `docs/design/architecture.md` and `docs/design/threat-model.md`: the system as built, and what threatens it. When code and `docs/design/` disagree, fix one of them in the same pull request; a change that adds a trust boundary or stores something new extends the threat model.
- `docs/decisions/`: decision records; `README.md` there lists them.

## Conventions

- Run `make check` before every push. `make help` lists the single gates.
- Before every push, run the `self-reviewing` skill on the branch and record its review; the pre-push hook refuses a push without one. `make install` installs the hooks of `lefthook.yml`, which also run the fast gates before each commit.
- For every item you leave out of a change (a review finding, a follow-up, a known gap), either do it in that change or file an issue for it in the milestone it belongs to before you open the pull request, and write the issue number wherever the item is listed. An item listed as deferred without an issue number counts as skipped.
- Start every source file with the two header lines, in the file's comment syntax: `SPDX-FileCopyrightText: <year> Peter van Liesdonk` and `SPDX-License-Identifier: MIT`.
- Write commit subjects as Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `build:`, `ci:`, `refactor:`, `chore:`) and sign off every commit with `git commit -s`.
- Pull requests are squash-merged: write a pull request's title as a Conventional Commit subject and its description so that it reads as the commit message on `main`.
- When a pull request builds on another open one, create both with `gh stack` (`gh stack init --base main <lower> <upper>`, then `gh stack submit --auto`) and run `gh stack sync` after the lower one merges. Never branch one pull request off another by hand: its history breaks when the lower one is squash-merged. The `stacking-prs` skill gives the order of work around these commands.
- Size a pull request from its plan before coding: one behaviour, named in the title without `and`, in at most five source files (instruction files such as this one and a `SKILL.md` count; tests, docs pages, reference pages, generated files, lockfiles and files that only gain a pointer do not; one mechanical edit repeated across files counts as one). Larger work becomes a stack of small pull requests (`gh stack`), one behaviour each. The changed lines in the counted files are the backstop: past 400, the pull request's description says why the change is still one behaviour; past 1,000, the work is re-planned and reimplemented, never carved. Procedure: the `authoring-issues-prs` skill, "Size the change before coding"; the reference page with the evidence for these numbers does not exist yet (#70).
- When fixing review findings, don't grow the pull request: a finding that needs new machinery becomes an issue. (The owner's rule.)
- Only the owner marks a pull request ready for review, approves it and merges it. The one exception is Renovate (`renovate.json5`, run by `.github/workflows/renovate.yml` with its own token, `RENOVATE_TOKEN`, which has no Administration rights): it merges its own routine updates (minor, patch, digest) once every check is green; a major update, the weekly lockfile refresh, a new Python, `uv_build`, `typescript-eslint` and every GitHub Action (Renovate's own included) wait for the owner. The release Renovate picks for a dependency is taken only once it is three days old, when it has a publish date; a GitHub Action update without one, such as the Renovate image, is taken at once and waits for the owner. Indirect dependencies, pins and the lockfile refresh are not held to that age (#115). Open a pull request as a draft; when its checks are green and your own review of it is done, tell the owner in the first line of your reply: its number, what it waits on, and the order to merge in when there are several.
- Claude reviews a pull request when the owner marks it ready for review, and again when the owner comments `@claude review` on it; a push starts no review. `REVIEW.md` says what that review leaves out and what it weighs more. Keep the text `@claude` out of an issue, a comment and a review unless you mean to call Claude: a workflow run starts on it, also inside a longer word.
- Record a rule the owner gives for this project in this file, in the change at hand or in a pull request of its own. An agent's own memory stays on one machine and is lost when work resumes elsewhere.
- Code under `src/rpg_tracker/domain/` imports the standard library and other domain modules only: no FastAPI, Pydantic or database imports, and none of the standard library's database modules (`sqlite3`, `dbm`, `shelve`) or modules that import or run code by name (`importlib` with all its submodules, `runpy`, `builtins`, `pkgutil`, `zipimport`, `code`, `codeop`, `timeit`); no bare call of `__import__`, `exec`, `eval` or `compile`, so those four names are reserved there, also for a function of the domain's own. `make boundary-server` (`scripts/check_boundary.py`) checks it; its list of by-name routes is best effort and incomplete (#92).
- Code under `client/src/lib/domain/` imports other domain modules only (`./x.ts`, `#lib/domain/x.ts`; its tests also `vitest`), holds no `.svelte` or `.svelte.ts` file, and uses no browser or Node API: no Svelte, no SvelteKit. `make lint-client` checks the imports and files with the domain block of `client/eslint.config.js`; `make boundary-client` checks the APIs with `client/tsconfig.domain.json`, which compiles the domain and its tests without the DOM and Node types; a global reached by a string key (`Reflect.get(globalThis, 'document')`) passes (#92). These client rules have no test of their own yet (#74).
- Change the server's API with the `changing-the-api` skill. The client calls the server only through `client/src/lib/api/client.ts`, whose types are generated (`make api-client`) and checked against the server (`make contract`).
- Take every text a user reads from `client/messages/en.json` (`m.some_message()`), never from a literal in a component.
- Run the Svelte plugin's `svelte-autofixer` on every `.svelte` file you write or change, until it reports nothing.
- Import a module under `client/src/lib/` as `#lib/...` with the file extension (`#lib/domain/purse.ts`), never as `$lib/...`; a file in the same directory may be imported relatively.
- After changing the client's dependencies, run `npm install` in `client/` and commit `package-lock.json`.
- Silence a lint or type finding on the one line or file that needs it, with the reason in a comment beside it.

## Review

For Claude's review of a pull request (`.github/workflows/claude-code-review.yml` and `claude.yml`):

- Run no test, build or gate. CI has run them, and a second run gives the same result. Read CI's result for the commit you review: the run of the workflow `CI` on that commit, the latest one that was not cancelled. Runs of other workflows do not count.
- Report a finding only when it is worth a change in this pull request or an issue of its own, and say which: "fix here", or "fix here or track in an issue". Leave out what is worth neither. "Worth considering in a follow-up" is not a finding.
- An item that the change, its description or a comment leaves for later is left out unless an issue tracks it and the issue's number stands where the item is listed. Report every one that is not.
- Open the report with the commit you reviewed and one of two verdicts:
  - `Ready to merge`: that CI run succeeded, the review posted no finding, and nothing is left out without an issue.
  - `Actions required`: followed by the actions as a numbered list, each with its place (`file:line`) and what to do. Every finding posted on a line is an action, and so is a CI run that failed, has not finished or does not exist.

## Testing

- Fast run: `make test` (both sides; `make test-server`, `make test-client`). Full run: `make check` (lint, types, the boundary checks, tests, coverage floors, the API contract, client build, references). CI also runs `make audit` (dependency audits, both sides) and `make secrets` (secret scan of the commits not on `origin/main`, or on the local `main` when `origin/main` has not been fetched; needs Docker), which `make check` leaves out.
- Sizes: `small`, `medium`, `large`. Every test carries exactly one.
  - Server: pytest marks (strict markers, `require_size` on). `tests/support/size_guard.py` fails a `small` test that sleeps or starts a subprocess, thread or network socket.
  - Client: Vitest tags, `{ tags: ['small'] }` on a test or a `describe`. A test with no size, two sizes or an unknown tag fails the run (#56: as an unhandled error, not as a failed file). `client/tests/support/small-guard.ts` fails a `small` test that waits on a real timer or starts a subprocess, thread or network socket; a local pipe passes, and so does a test double: fake timers, a spy, a stubbed global.
  - The client's guard does not see (#53): disk access; a reference to `spawnSync`, `Worker` or `setTimeout` taken before the test; module top level and `beforeAll`; work put off until after the test; DNS queries; `setImmediate`; a busy loop; `vi.waitFor` and `expect.poll`; a test that turns off fake timers from a `beforeAll`; tests under `test.concurrent`. Keep a `small` test free of these yourself.
- Large tests: the browser tests in `client/e2e/` (Playwright), each tagged `@large`. `make test-browser` runs them, and CI runs them on every pull request. Nothing enforces the tag yet (#108); automatic marking is not adopted.
- API tests: take the `client` fixture from `tests/api/conftest.py` and mark the test `anyio`. Starlette's `TestClient` starts a thread, so a `small` test that uses it fails.
- Component tests: put `// @vitest-environment jsdom` right after the header lines, render through `@testing-library/svelte`, and tag the tests `medium`.
- Fakes: `tests/fakes/` (server, empty so far) and `client/tests/fakes/` (created with the first fake); a fake added there passes the contract suite of the implementation it stands in for.
- Shared fixtures: the `conftest.py` of the directory whose tests use them.
- Order and warnings: random order on the server and in the client's Vitest tests (reproduce a server run with `--randomly-seed=N`, a Vitest run with `--sequence.seed=N`; the seed is in the run's first lines); on the server, warnings are errors and none is filtered; on the client, a lint warning and a `svelte-check` warning fail their gate (a Svelte compile warning fails `make types-client`, not the tests), and a Vitest test that logs through `console.warn` or `console.error`, or raises a Node process warning, fails. A test that expects a warning replaces the method: `vi.spyOn(console, 'warn').mockImplementation(() => undefined)`. A warning outside a test (module top level, `beforeAll`) or written to `stderr` directly is not seen (#54).
- Client test support: `client/tests/support/` holds the size check, the small-test guard and the warnings check. For a new check there, add a fixture under `fixtures/` and a case in `wiring.test.ts`, which runs Vitest on each fixture. A setup file that must undo something after each test wraps the test with `aroundEach`: Vitest skips the `afterEach` hooks after a failing one. Do not use `retry` or `test.fails` in a client test: both can hide what these checks find (#55).
- Timeout: 300 s per test, on both sides.
- Quarantine: not adopted; no scheduled run exists yet.
- Property tests: not adopted yet.
- Coverage, on each side: 90 % of statements, 80 % of branches, 90 % of lines changed against `origin/main` (diff-cover). `make coverage` holds all of them; `make test` alone holds none. The server's total floors are in `scripts/check_coverage.py`, the client's in `client/vite.config.ts`; the client's count everything under `client/src/` except generated code (Paraglide's output and `client/src/lib/api/generated/`), and `size-runner.ts`, `small-guard.ts` and `no-warnings.ts` under `client/tests/support/` (its setup files are watched by `wiring.test.ts` instead).
- CI: `.github/workflows/ci.yml` runs one job per gate and side (`make lint-server`, `make lint-client`, and so on) on every pull request and on `main`, with `UV_LOCKED=1` and `npm ci`: run `uv lock` after changing dependencies in `pyproject.toml`. The job `pr-title` (`make pr-title`, not part of `make check`) checks a pull request's title and runs only on pull requests. The job `test-browser` (`make test-browser`, not part of `make check`) installs Chromium with its system libraries and runs the browser tests. The job `CI Success` passes only when every gate did, except that it allows `pr-title` to be skipped outside pull requests. To add a gate, add a job that calls a `make` target and add its id to `needs` of `ci-success`. The one gate that calls no `make` target is `sonar`: the scan runs only in CI, because it needs the `SONAR_TOKEN` secret. It runs SonarQube Cloud on both coverage reports (settings in `sonar-project.properties`, behaviour in `docs/design/reference/sonarqube-cloud-ci-analysis.md`) and fails when the quality gate does; read a pull request's gate and issues with the SonarQube tools (`mcp__sonarqube__*`, project `pvliesdonk_rpg-tracker`).
- Test-practice plugin assets: version 1.0.0 in `tests/support/`, copied unchanged and excluded from Ruff.
- Known exceptions: the client's branch floor also counts branches the Svelte compiler emits (#51).

Load the `writing-tests` skill before writing or changing a test.
