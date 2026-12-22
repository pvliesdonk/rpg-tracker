# Repository foundation: design

Status: approved by the owner, 13 December 2026
Date: 13 December 2026
Owner: Peter van Liesdonk
Related: `2026-12-12-party-notebook-design.md` (the product, provisional) and `prototype/index.html`

Conventions in this document. This document was written by a designing agent. What the owner decided is in section 5 and in the lines of sections 1 to 3 marked **[owner]**; everything else is the designer's proposal, which the owner accepts or corrects by approving this document. Lines marked **[designer's call]** are the proposals most worth the owner's attention, because they recur in every later change or are hard to undo; the builder may object to them but should not silently change them. Lines marked **[builder's call]** are left to the builder. Lines marked **[check first]** rest on something the designer did not verify; the builder verifies it before building on it.

---

## 1. Intent

Give the party notebook a repository in which the product can be built properly from the first feature: every change passes the same gates, a person or an agent arriving cold can find how to work here, and the practices that are cheap on an empty repository and expensive to retrofit are in place before there is code to retrofit.

**[owner]** "We want to do this properly using best practices. Never quick or MVP, but properly architected and maintainable. Using proper CI and tests."

**[owner]** The owner does not care about the OpenSSF badge itself, but does care about including the best practices while they are still cheap. The badge criteria are used as a checklist of practices worth having.

**[owner]** (18 Dec 2026, #222) Not caring about the badge does not mean not wanting it: it is wanted when it comes at a reasonable price, not at any price. The passing badge waits for the first release, which two of its MUST criteria need.

What success looks like: a thin working slice (server answers, client shows it, image builds) has passed through every gate, each gate has been seen to fail when it should, and the first product feature can start without anyone having to decide how tests, reviews, contracts or documentation work.

## 2. Goals, non-goals, anti-goals

### Goals

1. Two toolchains, equally strict: a Python server and a TypeScript client, each with lint, type checks, sized tests and a coverage floor.
2. An enforced contract between server and client: a change to the API that the client does not follow fails CI.
3. Continuous integration that runs every gate on every pull request, with SonarQube Cloud analysing both languages.
4. The practices of the OpenSSF criteria at silver level, plus the gold-level ones that cost little now (section 8).
5. Agent instructions and project skills, so recurring project tasks are written down once and loaded when needed.
6. A place and a method for recording how external things behave (`researching-references`).
7. A roadmap for the product, charted with the `roadmapping` plugin.
8. A thin working slice that gives every gate something real to check.

### Non-goals

- Any product feature. No campaigns, lists, entries, database or authentication.
- A release pipeline, published images, signing or a changelog generator. These are designed when there is something to release (a roadmap milestone).
- A published documentation site.
- Obtaining the badge in this milestone: two passing criteria need a release (#222, First release milestone).
- A native app. Only the constraints in section 12 that keep one possible.

### Anti-goals

- A gate that is configured but never seen failing.
- Machinery copied from the sibling projects that refers to things this repository does not have (MCP tools, the copier template, checks that never report).
- Instruction files that restate what a skill or a document already says, and then drift.
- The client treated as second-class because the owner knows Python better.
- Machinery added for its own sake: every piece of the foundation names the practice it serves or the gate it feeds. This is not a licence to trim; where doing it properly and doing it quickly pull apart, properly wins (section 1).
- **[owner]** Sibling machinery copied without a reason ("do not copy them without reason").

## 3. Constraints

- The repository is public on GitHub (`pvliesdonk/rpg-tracker`), with one commit, no licence and GitHub's default labels.
- **[owner]** One maintainer today. The owner's gaming group may become co-maintainers, so nothing may assume a single person forever.
- SonarQube Cloud, organisation `pvliesdonk`. No project exists for this repository yet.
- The sibling projects (`/mnt/code/mcp-servers/markdown-vault-mcp`, `scholar-mcp`) show the owner's preferences. Nothing is copied from them without a reason that holds here.
- **[owner]** The product spec is provisional: approved at a high level, its detail taken with a grain of salt.
- Development happens largely through coding agents, so instructions, skills and checks must work for a session that has none of this conversation.

## 4. Approaches

### The stack

- **A. FastAPI server, SvelteKit client in single-page mode, one image. Chosen.** The server describes its API in a generated OpenAPI document; the client is built to static files that the server serves. The owner's reasons: his Python is stronger than his TypeScript, and he wants data model, API and interface loosely coupled. SvelteKit rather than plain Svelte with Vite because Svelte's documentation recommends it for new projects and plain Svelte usually needs a router added.
- **B. Server-rendered Python with htmx.** Leans hardest on Python. Rejected: the hard parts of this product are in the browser (the `@` popup above a phone keyboard, lists that must not move under a finger, unsent text kept on the device), and this approach turns the JSON API into HTML fragments, which gives up the separation.
- **C. Full-stack TypeScript.** Rejected in the product spec: no generated contract, all in the owner's weaker language.

### How to build the foundation

- **1. Generate from the siblings' template and strip.** Fastest start. Rejected: the template is for single-language MCP servers; most of what would be stripped is what makes it a template, and what remains would carry markers and references that mean nothing here.
- **2. Build up from this project's needs, porting named pieces. Chosen.** Each ported piece is listed in section 9 with what it depends on and what is edited.
- **3. Governance documents only, toolchain later.** Rejected once the stack was confirmed: gates configured against no code prove nothing, and the coverage floor and contract check are cheapest before the first feature.

### How far to take the criteria

Shaped for silver, with gold kept in reach. Passing-only was rejected because the silver additions (coverage floor, threat model, governance documents) cost little now. Gold needs a second maintainer and reviewer, which the project cannot meet today but may later.

## 5. Decisions the owner made

- The stack in 4A, with SvelteKit.
- Silver-shaped practices; gold-level ones included where cheap; the badge is taken when it is cheap, not pursued at any price.
- The roadmap uses the `roadmapping` plugin.
- Tests are set up with the `test-practice` plugin.
- SonarQube integration.
- Project tasks are written as skills; `researching-references` from the siblings is the foundation for research work.
- The Svelte plugin for Claude Code is used. FastAPI's own agent skills are installed with `uvx library-skills` once FastAPI is a dependency. A Python language server is available to agents.
- A native port stays possible if that is free; it is not a goal.

## 6. Repository shape

- **Layout [designer's call]:** the repository root is the Python project (`pyproject.toml`, `src/`, `tests/`, `scripts/`), and the client lives in `client/` with its own package manifest. Reason: the repository's own tooling (hooks, checkers, the references test) is Python run through `uv` from the root, and a symmetric `server/` plus `client/` layout would need a third place for it.
- **Names [designer's call]:** repository, Python package and image are `rpg-tracker` / `rpg_tracker`. "Party notebook" is the provisional name shown to users and is easy to change later; the package name is not.
- **Licence [designer's call]:** MIT, as in markdown-vault-mcp. Every source file carries a copyright line and an SPDX licence identifier, checked in CI **[check first:** whether the REUSE tool fits both languages and generated files**]**.
- **Documentation tree [designer's call]:**
  - `docs/design/`: the specification of the system as built. It starts with the architecture of the thin slice and a threat model, and grows as product parts are redone. When code and `docs/design/` disagree, one of them is fixed in the same pull request.
  - `docs/decisions/`: decision records. The first ones record the stack, the layout, and the single-process constraint noted in section 13.
  - `docs/design/reference/`: how external things behave (section 9).
  - `docs/design/roadmap.md`: the roadmap index.
  - `docs/contribute/`: how to work here, including the criteria map (section 8).
  - `docs/superpowers/specs/`: working specs written with an agent. Committed here, unlike in the siblings, because the product spec is the only record of the product's intent. The product spec's header changes from "approved" to "provisional input".
  - `prototype/`: committed as the visual reference.

## 7. Toolchains and the thin slice

### Server

- `uv` for environments and locking; one supported Python version, the one in the image **[builder's call:** which**]**.
- Ruff for lint and format with a strict rule set that includes security and complexity rules; mypy in strict mode. Complexity limits apply to all code from the first commit **[designer's call]**. The siblings check them only on changed lines because they had existing code to exempt; this repository has none.
- A language server for Python that Claude Code's LSP tool can use **[builder's call:** which; done when the tool answers a definition lookup on a server file**]**.

### Client

- SvelteKit in single-page mode, built to static files; TypeScript in strict mode.
- ESLint, Prettier and `svelte-check`; Vitest for unit and component tests; Playwright for browser tests. Package manager is **[builder's call]**, with a committed lockfile.
- Svelte files are written and reviewed with the Svelte plugin's tools.

### The contract between them

- The server produces its OpenAPI document; a typed client is generated from it and committed **[designer's call]**, so an API change shows up in review as a diff on the generated client.
- CI regenerates the client and fails if the result differs from what is committed.
- The client's own code calls the server only through the generated client.

### Boundaries checked by tooling **[designer's call]**

One rule on each side, enforced by a checker rather than by convention: code that holds domain rules imports no framework. On the server that means no web framework in the domain package; on the client, no Svelte and no browser-only APIs in the domain module. Tools are **[builder's call]**. Further layers are added when the product design calls for them, not now.

### The thin slice

Enough to exercise every gate, and no more:

- one server endpoint that reports the version;
- one page that calls it through the generated client and shows the result, with a component test;
- one domain function on each side with unit tests;
- one browser test at phone width, which also runs an automated accessibility check;
- one image that serves both, and a compose example.

It contains no database and no authentication. It is deleted or absorbed as product code arrives.

### Tests

Set up with `test-practice:setting-up-tests` on both sides. That skill presents the pieces it will adopt and asks for confirmation before writing files; the set below is the designer's proposal for that step, and any deviation the skill's audit suggests comes back to the owner.

| Piece | Server (pytest) | Client (Vitest, Playwright) |
|---|---|---|
| Sizes `small`, `medium`, `large`, unknown label fails | adopt | adopt; rebuilt per the skill's guidance for other languages |
| Every test must carry a size | on | on |
| A small test may not sleep, spawn, thread or open a socket | adopt (plugin asset) | adopt where the runtime allows; blind spots listed |
| Large tests marked by what they use | browser tests are large | Playwright tests are large |
| Random order, warnings as errors, per-test timeout | adopt | adopt |
| Shared fakes, each passing the real thing's contract suite | adopt, empty | adopt, empty |
| Coverage floor | 90% statements, 80% branches, total; 90% on changed lines | the same |
| Property tests, quarantine, mutation testing | not yet | not yet |

- **Coverage floors [designer's call]:** set at the gold figures from the first test, because a floor is only cheap to hold if it was never lower. Changed-line coverage is a required check, not advisory as in the siblings.
- **What the client floor counts [designer's call]:** everything the project writes in `client/`: the domain module, state, components and routes. Only generated code (the API client) is left out, on both sides and in SonarQube. Components are covered by component tests, which are medium-sized and run in the pull-request selection; browser tests do not feed coverage. So the foundation includes a component-test harness, and the thin slice's page has a component test. Reasons: counting only framework-free code would make the interface second-class, which is an anti-goal; merging coverage from browser runs is fragile and makes large tests carry the floor. The cost is held down by the boundary rule, which keeps logic out of components so they stay thin.
- **Where large tests run [designer's call]:** on pull requests as well as after merge, while the suite is small enough. The skill's default is after merge only; the reason to differ is that browser tests are the only check of the product's most important flow, and finding a break after merge defeats the gate. Revisit when the pull-request run passes ten minutes.

  **Replaced [owner], 22 December 2026** ([#406](https://github.com/pvliesdonk/whatshisname/issues/406)): the browser tests run in CI after merge, on `main` and on a manual run, as the `test-practice` plugin advises, and before merge only on Renovate's pull requests, whose non-major updates merge unread (threat model, T11). Its [page on CI pipelines](https://github.com/pvliesdonk/claude-plugins/blob/52f3ce548c0327eaf2c93bfa2648fd24e9bdfbc2/plugins/test-practice/skills/writing-tests/references/ci-pipeline-design.md), "Presubmit, postsubmit and land-time stages", records the research behind that, Software Engineering at Google, chapter 23: before merge only fast, reliable tests. A break is found on `main`, where a failed `CI Success` keeps the image from being published; before a push whose changes reach what the tests exercise, `AGENTS.md` asks for them locally.
- **Property tests:** adopted with the first domain rules (ordering, nesting, purse arithmetic are natural fits), not in the foundation.
- **Tests generated from the API description [designer's call]:** a test that exercises every endpoint in the OpenAPI document with generated inputs, wired in the foundation against the one endpoint so it grows with the API. This is the project's dynamic analysis. **[check first:** the tool; Schemathesis is the first candidate**]**.

## 8. The practice checklist

The criteria are recorded as a reference page (section 9, [`docs/design/reference/openssf-best-practices-criteria.md`](../../design/reference/openssf-best-practices-criteria.md)), researched from the criteria pages themselves. `docs/contribute/` holds a criteria map: one row per criterion at passing, silver and gold, saying met, not yet, or not applicable, and where. The map is how "we follow the practices" stays checkable without the badge.

### Met by the foundation

- **Basics:** licence in the standard place; a README that says what this is, its status and how to start; `CONTRIBUTING.md` with the process, the requirements for a contribution, the coding standards and the test policy; a code of conduct; a governance document naming roles and how decisions are made; a quick start for developers that installs everything and runs every check with one documented command.
- **Change control:** public repository, conventional commit subjects and pull-request titles checked in CI, semantic versioning stated.
- **Reporting:** issue forms; `SECURITY.md` with private reporting through GitHub, response times and credit; a documented process for handling a vulnerability report.
- **Quality:** coding standards enforced automatically on both sides; the test policy written as a requirement in the contribution and pull-request instructions; strict warnings; dependencies listed in lockfiles and monitored for known vulnerabilities; automated updates.
- **Security:** a threat model with trust boundaries, written as the start of an assurance case and extended as the product grows; a statement of what users can and cannot expect; input validation as a stated design rule.
- **Analysis:** static analysis on every pull request (Ruff's security rules, CodeQL for Python, TypeScript and workflows, SonarQube); dynamic analysis through the generated API tests.
- **Gold-level, included because cheap:** copyright and licence per file; documented code-review standards (`REVIEW.md`); issues labelled as small tasks for newcomers when they exist; the gold coverage figures; pull requests required for every change, so that review by a second person later is a change of one number.

### Designer's calls the owner should look at

- **Sign-off [designer's call]:** contributors certify their right to contribute with a `Signed-off-by` line on every commit (the Developer Certificate of Origin), checked in CI. Silver recommends it; it costs one flag per commit and cannot be added to history afterwards.
- **OpenSSF Scorecard [designer's call]:** a scheduled workflow that scores the repository's own practices (pinned actions, token permissions, branch protection). Actions are pinned by commit hash and workflows get least-privilege permissions regardless.
- **Accessibility and translation [designer's call]:** two product-level habits start in the thin slice because they are painful to retrofit. Browser tests run an automated accessibility check. Text shown to users comes from a message catalogue, not from literals in components; only English ships.
- **No prose linter [designer's call]:** the siblings lint documentation with Vale. Left out until there is a published documentation site to protect.

### Recorded as not met

- A second person who can act if the maintainer is lost, and a second reviewer. The governance document says so and says what changes when co-maintainers join.
- Signed releases, release notes and an upgrade path: no release exists yet. Designed with the first release.
- A security review: scheduled before the first release, as a roadmap item.
- Reproducible builds: unknown whether achievable for the image; filed as an open question.

## 9. Agent instructions, skills and references

### Instructions

- `AGENTS.md` holds the instructions; `CLAUDE.md` is a one-line import of it. `AGENTS.md` stays short: conventions, the gates, pointers to documents and skills. It restates nothing a skill or document owns.
- Skills live in `.agents/skills/`, with relative symlinks in `.claude/skills/`. A test checks the shape, ported from the siblings and trimmed to this repository's skills. It must cope with the symlinks that `library-skills` adds, which point into installed dependencies and are broken until dependencies are installed.
- Plugins this repository expects (roadmapping, test-practice, Svelte) are recorded so that a fresh clone tells an agent what to enable **[check first:** how Claude Code project settings declare expected plugins**]**.
- Every post an agent makes on GitHub under the owner's account ends with the siblings' agent-authored footer, reproduced verbatim in `CONTRIBUTING.md`.

### Skills ported from the siblings, with edits

| Skill | Comes with | Edits |
|---|---|---|
| `researching-references` | `scripts/check_references.py`, its test, the page template, the `docs/design/reference/` bundle with `index.md` and `log.md` | Remove the test's imports of the sibling's package and the two tests that use them; let a claim be pinned to a client test as well as a pytest test |
| `self-reviewing` | `scripts/check_self_review.py`, the pre-push hook, `REVIEW.md` | Add the TypeScript and Svelte suppression comments (`eslint-disable-next-line`, `@ts-expect-error`, `prettier-ignore`, `svelte-ignore`) to its exclusions; drop the integration-branch paragraph. The CI checks are not restated: what a review must not repeat is in `REVIEW.md` (owner's decision, #150) |
| `authoring-issues-prs` | Issue forms (bug, feature, research, decay, question), the pull-request template, labels, the pull-request size reference page | Replace MCP examples; point at the plugin's roadmap model (a milestone is an epic) instead of parent issues; drop the north-star section from the template |
| `repository-protection` | Rulesets as files, a way to apply them | Drop the release-pipeline sentence and the release and integration branch patterns |
| `stacking-prs` | Depends on the two above | None |

### Not ported

- `tool-registration`, `designing-tool-outcomes`, `writing-model-facing-text`, `config-contract`: about MCP servers.
- `releasing`, `writing-release-notes`: no release flow yet.
- `roadmapping`: the plugin is used instead of the siblings' fork.
- `writing-documentation`: built on the template's documentation contract. A short page in `docs/contribute/` says where each kind of document goes.
- `logging-standard`: its framework half is about MCP. The message grammar and its conformance test are worth having; they arrive as a new, shorter skill with the first product code that logs **[designer's call]**.

### New project skills

Written when their task first exists, not before. One exists in the foundation: **changing the API** (change the server, regenerate the client, pass the contract check). Others (adding a migration, adding a design token, adding a domain rule) come with the milestones that create those tasks.

### First reference pages

Each is a research task done with `researching-references`, and each replaces a **[check first]** in this document:

- the OpenSSF criteria at all three levels;
- SonarQube Cloud analysis from CI for two languages: coverage formats, pull-request analysis, how a failed quality gate fails a job;
- a SvelteKit single-page build served by a Python server: fallback page, base paths, cache headers.

## 10. Continuous integration and local gates

### On every pull request

Lint and format, both sides; type checks, both sides; tests with coverage, both sides; browser tests; the contract check; the boundary check; the generated API tests; SonarQube; dependency audit, both ecosystems; secret scan; CodeQL; licence-header check; sign-off check; pull-request title.

**[owner]** 16 December 2026: the image build left this list. A build that is never published checks a stand-in for whatever is deployed, and its base-image pulls depend on a Docker Hub credential the project does not control (`docs/design/reference/container-image-ci.md`). How the image is built, checked and delivered is decided with the "Running at home" milestone (#2); Foundation keeps the Dockerfile, the compose example and `make image-check` as a local check.

**[owner]** 22 December 2026: the browser tests left this list, except on Renovate's pull requests; they run after merge (section 7, "Where large tests run").

One job named `CI Success` depends on all of them and is the only check the branch rules require **[designer's call]**, as in the siblings, so adding a gate never means editing the rules.

### SonarQube Cloud

- Project key `pvliesdonk_rpg-tracker`; analysis runs from CI, with automatic analysis off.
- Coverage from both languages reaches the scan; the token lives in a job separate from the one that ran the tests.
- A failed quality gate fails the job: the scanner waits for the gate (`sonar.qualitygate.wait`) and exits non-zero when it fails, as `docs/design/reference/sonarqube-cloud-ci-analysis.md` records. Where the token is absent (a fork), the scan is skipped with a notice.
- Agents read the gate and its issues through the SonarQube tools before calling a review round complete.

### Local

- Pre-commit hooks mirror the fast CI checks; the pre-push hook requires a recorded self-review.
- One documented command runs every gate locally **[builder's call:** the runner**]**.

### Dependency updates

Renovate, as in the siblings, covering Python, npm, GitHub Actions and the image base; routine updates merge themselves when CI is green, major ones wait for a person **[designer's call]**.

### Branch rules

- Rulesets are files in the repository, and the live settings match them **[builder's call:** applied by a workflow as in the siblings, or applied once by hand and checked**]**.
- `main` requires a pull request and `CI Success`. Required approvals are zero today; the governance document names the day that becomes one.
- Squash merges only **[designer's call]**.

## 11. The roadmap

- Charted with the `roadmapping` plugin after this design is approved: an index at `docs/design/roadmap.md` holding the argument, one GitHub milestone per epic with an acceptance outcome and a refinement issue, research issues with an appetite.
- The foundation is the first milestone and is refined at once; its features are the pull requests that build it.
- The product milestones are proposed to the owner as a list before anything is created on GitHub. The product spec's intent enters the roadmap as the owner's; its detail enters as provisional and is re-examined when each milestone is refined.
- `AGENTS.md` carries a pointer to the index, never its content.

## 12. Keeping a native app possible

Svelte Native renders native views, not HTML, so interface components would be rewritten for it; only framework-free TypeScript would carry over. The cheaper route is wrapping the same single-page build in a native shell (SvelteKit's documentation names Tauri and Capacitor), which the single-page choice already allows.

Three constraints keep both routes open at no extra cost:

- domain logic and the generated API client stay free of Svelte and browser-only APIs (the boundary rule in section 7);
- the client does not assume the API is at the same origin; the base address is configuration;
- the authentication design leaves room for a mode that is not a browser redirect, which the product spec already requires.

Nothing else is built for this.

## 13. Open questions carried to the roadmap

Each becomes a recorded unknown or a research issue when the roadmap is charted. None blocks the foundation.

- Live updates held in the server's memory mean one server process. Fine for six people; to be recorded as a decision rather than left as an accident.
- Whether change history and the live-update stream are one mechanism or two. This shapes the write path of the first product milestone.
- How forward-auth login behaves in a web app installed on a phone's home screen.
- Whether the image can be built reproducibly.

## 14. What the owner must do

- Create the SonarQube Cloud project for this repository, turn automatic analysis off, and add `SONAR_TOKEN` as a repository secret.
- Give Renovate access (the token or app the siblings use).
- Provide whatever applies the rulesets: an admin token as a secret, or apply them once.
- Confirm two-factor authentication is on for the GitHub account.
- Approve the list of milestones, issues and labels before they are created.

## 15. Done when

- A fresh clone, following the README, installs everything and runs every gate with the documented command.
- The thin slice passes every gate in CI, and the image serves the page.
- Each gate has been seen failing on a throwaway change made to trip it: lint, types, a test, each coverage floor, the small-test guard, the contract check, the boundary check, the secret scan, the SonarQube gate, the pull-request title, the licence header, the sign-off. The failures are recorded in the pull request that adds the gate.
- A new agent session, given only the repository, finds the instructions, the skills, the roadmap index and the criteria map.
- The roadmap index and its milestones exist.

## 16. Left to the builder

Marked **[builder's call]** above, plus:

- exact versions of every tool, pinned through the lockfiles and kept current by Renovate;
- the order and size of the pull requests that build the foundation, within the rule that branch protection is switched on once `CI Success` exists;
- file and module names inside `src/` and `client/`;
- wording of the governance, security and contribution documents, in plain English.
