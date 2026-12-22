# A testing practice of our own (#406, #407, #165)

#407 asks for this repository's own `writing-tests` skill, ported from markdown-vault-mcp's (at 6489ba4) and the `test-practice` plugin (claude-plugins at 52f3ce5), tailored to the server and the client, with the references it rests on extended for this repository's stack (#165) and an audit of the existing tests against it. #406 moves the browser tests in CI to after merge, by the owner's decision of 22 December 2026. The decisions are on the issues; the owner agreed to every proposal on 22 December 2026.

It ships as one stack (`stacking-prs`), one layer at a time, each built by its own subagent and settled before the next starts. Every port starts with a commit that copies the source byte for byte; each departure is a commit of its own, listed with its reason in the pull request.

## 1. ci: run the browser tests after merge only

#415, branch `ci/406-browser-tests-after-merge`, base `main`. Closes #406.

- `test-browser` runs on a push to `main`, on a manual run and on Renovate's pull requests, not on any other pull request; `CI Success` accepts it as skipped only on a pull request that is not Renovate's.
- The gates in `AGENTS.md` say to run `make test-browser` before a push whose changes reach `client/`, `src/`, the lockfiles or `client/e2e/`, and never beside `make check`; `README.md`, `docs/design/architecture.md`, `lefthook.yml` and the foundation design's section 7 follow.

## 2. docs(reference): port the test-practice references from markdown-vault-mcp

#417, branch `docs/407-port-test-references`, base `ci/406-browser-tests-after-merge`. Refs #407.

- The seven pages of markdown-vault-mcp's `docs/design/reference/` at 6489ba4 (`test-sizes-and-levels`, `unit-test-design-and-doubles`, `pytest-test-design`, `python-property-and-coverage-testing`, `openssf-best-practices-testing`, `ci-pipeline-design`, `github-actions-ci-mechanics`), with `index.md` and `log.md` entries.

## 3. docs(reference): what testing practice says about this repository's client and server tests

Base `docs/407-port-test-references`. Ships as two pull requests, the second stacked on the first.

### 3a. docs(reference): what testing practice says about the client's tests

#419, branch `docs/165-client-test-references`, base `docs/407-port-test-references`. Refs #165.

- New pages beside the ported ones, written with `researching-references`: Vitest and Svelte component tests, Playwright browser tests and how many combinations are worth running, SvelteKit with the static adapter.

### 3b. docs(reference): what testing practice says about the server's tests and the API contract

#420. Base: 3a. Closes #165.

- Testing sections for FastAPI and Authlib and the API contract where the existing pages have none.

## 4. feat: a writing-tests skill of our own

#421, branch `feat/407-writing-tests-skill`, base `docs/165-server-test-references`. Refs #407.

- `.agents/skills/writing-tests/` from markdown-vault-mcp's skill, its client rules from layer 3; `docs/design/testing.md` from its "Testing Strategy" section; pointers in `AGENTS.md`, `REVIEW.md`, `CONTRIBUTING.md`; the plugin leaves `.claude/settings.json` and `README.md`.

## 5. docs: audit the tests against the writing-tests skill

#422, branch `docs/407-test-audit`, base `feat/407-writing-tests-skill`. Closes #407.

- A page listing each violation (the rule and its source, where, what it costs); a `decay` issue per group worth fixing, `quality-floor.spec.ts`'s combinations first.
