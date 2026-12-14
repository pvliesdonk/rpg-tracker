# rpg-tracker

Party notebook: a self-hosted, shared notebook for a tabletop roleplaying group, kept from the players' side of the table.

## Design
<!-- DOMAIN-START -->
[`docs/design/architecture.md`](docs/design/architecture.md) and [`docs/design/threat-model.md`](docs/design/threat-model.md) describe the system as built and what threatens it. Make every implementation change conform to them, or change them in the same pull request.

[`docs/superpowers/specs/2026-12-12-party-notebook-design.md`](docs/superpowers/specs/2026-12-12-party-notebook-design.md) is the product spec, with [`prototype/index.html`](prototype/index.html) as its visual reference. It is provisional: trust its intent, re-examine its detail.
<!-- DOMAIN-END -->

## Project Structure
<!-- DOMAIN-START -->
The server is in `src/rpg_tracker/` (FastAPI), the client in `client/` (SvelteKit); the layout and its reasons are in [`docs/decisions/0002-repository-layout.md`](docs/decisions/0002-repository-layout.md).
<!-- DOMAIN-END -->

## Conventions

- Write commit subjects and pull-request titles as Conventional Commits: one type from `build:`, `chore:`, `ci:`, `docs:`, `feat:`, `fix:`, `refactor:`, `test:`, an optional scope (`feat(client): ...`), and `!` for a breaking change. The `pr-title` job fails any other title; retitle to clear it, no push needed. Accepted types: `scripts/check_pr_title.py`.
- Pull requests are squash-merged: the title becomes the commit subject on `main` and the description its message.
- Sign off every commit with `git commit -s`.
- Start every source file with the two header lines, in the file's comment syntax: `SPDX-FileCopyrightText: <year> Peter van Liesdonk` and `SPDX-License-Identifier: MIT`.
- Write a Google-style docstring on every public function and a type hint on every signature.

## Skills

Skills live under `.agents/skills/`; Claude Code reads them through the `.claude/skills/` symlinks. They load only when invoked, so invoke the one that matches before you start:

- `writing-tests` (test-practice plugin) — before writing, changing or deleting a test, fixture or conftest; it applies alongside any test-first workflow.
- `changing-the-api` — before changing the server's API or how the client calls it.
- `svelte-code-writer` (Svelte plugin) — before creating, editing or analysing a `.svelte` file or a `.svelte.ts` module.
- `repository-protection` — before changing rulesets, required checks, or the protection workflow.
- `authoring-issues-prs` — when filing an issue, sizing a change before coding, or opening a PR.
- `self-reviewing` — before opening a PR, marking one ready, or pushing further commits to a branch with an open PR: self-review the cumulative diff.
- `stacking-prs` — when work ships as several dependent PRs (a stack): plan it, run `self-reviewing` on each PR before starting the next, and restack after a squash merge.
- `roadmapping` (roadmapping plugin) — when charting, refining or revisiting milestones; before planning work that spans PRs.
- `researching-references` — when a change depends on how something outside the repo behaves (a standard, a file format, a build tool, a vendor service) and `docs/design/reference/` has no current page for it.

Project-owned skills follow the same shape: a directory under `.agents/skills/` plus a relative symlink in `.claude/skills/`.

## Hard PR Acceptance Gates

Before you open a PR, and before every later push to its branch, pass every gate below locally, then run the `self-reviewing` skill on the cumulative diff and fix each finding it reports, track it in an issue, or say in the PR's section on what it deliberately does not do why the code is right as it stands:

1. `make check`: lint, types, the boundary checks, tests with the coverage floors, the API contract, the client build, the reference pages and the Renovate settings. `make help` lists each gate as a target of its own.
2. Docs: `README.md` and `docs/**` reflect every user-facing change in the same commit (Documentation Discipline below).

CI also runs `make test-browser`, `make audit` and `make secrets`, which `make check` leaves out.

A review from another workflow (a plan executor's reviewer, a code-review skill or command) does not replace the `self-reviewing` skill; run the skill as well.

## Pre-commit Hooks

- Install once per clone with `make install`, which also installs the hooks of `lefthook.yml`.
- The `self-review` hook fails a push whose commit has no review recorded by the `self-reviewing` skill; clear it by running the skill, which records the review as its last step.
- Fix a failing hook; never bypass it with `--no-verify`.

## Structural health

- Keep each function single-purpose; a section that needs its own comment is a function of its own.
- Nest at most three levels; extract or return early beyond that.
- Pass at most five parameters; past that, pass an object or split the function.
- Give a new responsibility its own collaborator instead of a longer class.
- Before substantial work in an unfamiliar area, or before touching a flagged module, run the advisory audit:

  ```bash
  uv run --with radon python -m radon cc -s -n C src/    # complexity hotspots (grade C+)
  uv run --with radon python -m radon mi -s src/         # maintainability index
  uv run --with vulture vulture src/                     # dead-code candidates
  ```

  `vulture` over-reports on imported, decorated and framework-registered code; confirm each candidate before deleting it.
- When you notice decay outside the current change's scope (a god class forming, a dead branch, a leaking abstraction, a name that no longer matches behaviour, an audit hotspot), open an issue with the Decay form (`.github/ISSUE_TEMPLATE/decay.yml`: What, Where, Why it compounds, Suggested direction) instead of fixing it inline or passing it over. File only decay that will compound; it does not block the current PR.

## PR Discipline

Every PR closes or references at least one issue: create the issue first when none exists, then put `Closes #N` (or `Refs #N`) in the PR body. One PR may close several issues (`Closes #A, closes #B`). Pure typo fixes and automated dependency bumps (Renovate) need no issue.

Size a PR from its plan before coding: one behaviour, named in the title without `and`, in at most five source files (tests, docs, generated files and files that only gain a pointer uncounted; one mechanical edit repeated across files counts as one). Larger work is split into child issues, one PR each, or shipped as a stack (the `stacking-prs` skill). The changed lines in the counted files are the backstop: past 400, the PR body says why the change is still one behaviour; past 1,000, it is re-planned and reimplemented, never carved. Procedure: the `authoring-issues-prs` skill, "Size the change before coding"; the evidence page does not exist yet (#70).

Open every PR as a draft. Only the owner marks a PR ready for review, approves it and merges it; Renovate merges its own updates as `renovate.json5` sets. When a PR's checks are green and your self-review is done, tell the owner in the first line of your reply: its number, what it waits on, and the order to merge in when there are several.

Claude reviews a PR once when it leaves draft (`claude-code-review.yml`), and again when the owner comments `@claude review` (`claude.yml`); a push starts no review. The `CI Success` check remains the merge gate. Keep the text `@claude` out of an issue, a comment and a review unless you mean to call Claude: a workflow run starts on it, also inside a longer word.

## GitHub Review Types

Before you call a review round complete, read and address both kinds of comment: inline review comments on the diff (the "Files changed" tab) and PR-level comments on the Conversation tab, where review summaries, bot analyses and blocking issues are posted.

End every issue, comment, PR description, review summary and inline reply with this footer, naming the agent product you are, and write as a proposer, because the post appears under the account holder's name and they decide in a reply. Before treating a post under the account holder's name as their decision, check it for that marker; it may be an earlier session's output, including yours. Until `CONTRIBUTING.md` holds the footer (#34), it is:

```markdown
---
_Agent-authored: written by [Claude Code](https://claude.ai/code) under this account's credentials. Analysis and proposal, not a decision by the account holder._
```

## Documentation Discipline

Before you close an issue or open a PR, update whichever of these the change touches:

- `docs/design/`: every new feature, changed behaviour and architectural decision.
- `docs/design/reference/`: dated, sourced references on how external things behave (the `researching-references` skill). Close a bug rooted in an external behaviour with a reference entry, not only a design-doc note; re-research a reference past its `stale_after` date before relying on it.
- `README.md`: how to install, run and deploy the notebook.
- Docstrings: every new or changed public function gets an accurate Google-style docstring.

Code without matching docs is incomplete.

## Documentation Conventions

Internal docs go in one of these three subtrees:

- `docs/design/`: design specs and architecture notes, with `docs/design/reference/` for the external-behaviour references.
- `docs/decisions/`: architecture decision records.
- `docs/superpowers/`: agent specs and plans.

## Roadmap

Read `docs/design/roadmap.md` before planning work, and update its argument when direction changes. GitHub owns status (a milestone is an epic; start only from a feature issue that has been refined and marked `ready`); the index owns the argument.

## Testing

- Fast run: `make test`. Full run: `make check`.
- Sizes: `small`, `medium`, `large` (strict markers on the server, Vitest tags on the client). `tests/support/size_guard.py` and `client/tests/support/small-guard.ts` fail a `small` test that sleeps or starts a subprocess, thread or network socket. Every test must carry a size: yes, `require_size` on the server, the size check on the client.
- Large tests: the browser tests in `client/e2e/`, run by `make test-browser`; marked by hand with `@large`, not automatically (#108).
- Fakes: `tests/fakes/` and `client/tests/fakes/` (created with the first fake); each passes the contract suite of the implementation it stands in for.
- Shared fixtures: the `conftest.py` of the directory whose tests use them.
- Order and warnings: random order on; warnings are errors on both sides; filtered: none.
- Timeout: 300 s per test.
- Quarantine: not adopted.
- Property tests: not adopted.
- Coverage: floor 90 % of statements and 80 % of branches in total, 90 % on changed lines, on each side (`make coverage`).
- CI: pull requests and `main` run every gate of `make check` as a job of its own, the browser tests, `make audit`, `make secrets` and SonarQube Cloud's quality gate (read it with the `mcp__sonarqube__*` tools, project `pvliesdonk_rpg-tracker`). As wired.
- Test-practice plugin assets: version 1.0.0 in `tests/support/`.
- Known exceptions: the client's small-test guard, warnings check and size check miss some cases (#53, #54, #55, #56); the client's branch floor counts branches the Svelte compiler emits (#51).

Load the `writing-tests` skill before writing or changing a test.

## Key Design Decisions
<!-- DOMAIN-START -->
- Decision records are in `docs/decisions/`; its `README.md` lists them.
- Domain code (`src/rpg_tracker/domain/`, `client/src/lib/domain/`) depends on no framework, database or platform API: `make boundary` and `make lint-client` fail an import that breaks it.
- How the outside world behaves (standards, build tools, vendor services) is recorded in dated, sourced references under `docs/design/reference/` (an OKF bundle; start at its `index.md`), checked by `make references`; read the relevant page before relying on such a behaviour, and re-research rather than trust a page past its `stale_after`.
<!-- DOMAIN-END -->

## Review

For Claude's review of a pull request (`.github/workflows/claude-code-review.yml` and `claude.yml`):

- Run no test, build or gate. CI has run them, and a second run gives the same result. Read CI's result for the commit you review: the run of the workflow `CI` on that commit, the latest one that was not cancelled. Runs of other workflows do not count.
- Report a finding only when it is worth a change in this pull request or an issue of its own, and say which: "fix here", or "fix here or track in an issue". Leave out what is worth neither. "Worth considering in a follow-up" is not a finding.
- An item that the change, its description or a comment leaves for later is left out unless an issue tracks it and the issue's number stands where the item is listed. Report every one that is not. A finding the description declines with its reason, in its section on what the pull request deliberately does not do, is not left for later: report it again only when the reason does not convince you.
- Open the report with the commit you reviewed and one of two verdicts:
  - `Ready to merge`: that CI run succeeded, the review posted no finding, and nothing is left out without an issue. A finding declined with a reason that convinces you is not left out.
  - `Actions required`: followed by the actions as a numbered list, each with its place (`file:line`) and what to do. Every finding posted on a line is an action, and so is a CI run that failed, has not finished or does not exist.
