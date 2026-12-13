# Client slice with its gates: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A minimal SvelteKit single-page client exists in `client/`, and every client-side gate (lint, format, types, sized tests, coverage floors, build) has something real to check and has been seen failing.

**Architecture:** `client/` is an npm project of its own beside the Python project at the root. SvelteKit builds it to static files with a fallback page; nothing is rendered on a server. `client/src/lib/domain/` holds framework-free rules; routes show text from a message catalogue (Paraglide, English only). Tests run in Vitest: unit tests in Node, component tests in jsdom, each carrying a size tag. The root `Makefile` gains one target per gate and side; CI runs one job per target under `CI Success`.

**Tech stack:** Node 26, npm 12, SvelteKit 3, Svelte 5, Vite 8, TypeScript 6, Vitest 5 with the v8 coverage provider, ESLint 10 with typescript-eslint and eslint-plugin-svelte, Prettier, svelte-check, Paraglide JS 3, jsdom, `@testing-library/svelte`, diff-cover (from the root's uv environment), GNU make.

**Spec:** `docs/superpowers/specs/2026-12-13-repo-foundation-design.md`, sections 6, 7 (Client, The thin slice, Tests), 8 (translation), 10 and 12. Issue: #17.

**Skills to load while executing:** `test-practice:setting-up-tests` (this plan is its "adopt" step for the client; the piece list is below), `test-practice:writing-tests` before any test, `superpowers:test-driven-development`, `svelte:svelte-code-writer` before any `.svelte` file. Pass every `.svelte` file through the Svelte MCP `svelte-autofixer` until it reports nothing.

## Two pull requests

| | Branch | Tasks | Closes |
|---|---|---|---|
| A | `feat/client-toolchain` | 1 to 5: toolchain, slice, catalogue, Vitest's own settings, Makefile, CI | "Part of #17" |
| B | `feat/client-test-guards`, cut from `main` after A is merged | 6 to 8: the project's own test support code, with its tests | "Closes #17" |

B is the hunk a reviewer could reject on its own: it replaces Node built-ins while a test runs. Together the two are far past a reviewable size.

## Test pieces for the client (the owner confirms this table)

The design's table says "adopt" for each; this is how each is rebuilt in Vitest, and where it deviates.

| Piece | Client | In |
|---|---|---|
| Sizes `small`, `medium`, `large`; unknown label fails | Vitest tags with `strictTags: true` | A |
| Every test must carry a size | a custom runner fails a file with an untagged or doubly tagged test | B |
| A small test may not sleep, spawn, thread or open a socket | a setup file replaces the calls while a small test runs; blind spots listed in `AGENTS.md` | B |
| Large tests marked by what they use | not yet: no large test exists until the Playwright suite of #21 | #21 |
| Random order | `sequence.shuffle`, seed printed | A |
| Warnings as errors | lint with `--max-warnings=0` and `svelte-check --fail-on-warnings` (A); a test that logs `console.warn`, `console.error` or a process warning fails (B) | A, B |
| Per-test timeout | 300 s, the server's figure: it bounds a hang, not speed | A |
| Shared fakes | `client/tests/fakes/`, created with the first fake | A (recorded) |
| Coverage floors | 90 % statements and 80 % branches through Vitest thresholds; 90 % of changed lines through diff-cover | A |
| Property tests, quarantine, mutation testing | not yet | n/a |

Deviations from the design, for the owner to accept or refuse:

- **Three files stay outside the coverage floor**, where the design counts everything the project writes in `client/`: the two setup files (`small-guard.setup.ts`, `no-warnings.setup.ts`) and `vite.config.ts`. Vitest leaves setup files and its own config out of coverage and offers no override. The setup files are kept to a few lines of wiring, their logic lives in modules that do count, and `wiring.test.ts` fails when the wiring is gone.
- **The fakes directory is recorded, not created.** The design says "adopt, empty"; git keeps no empty directory, and the server's `tests/fakes/` exists only because a Python package needs `__init__.py`.

Between A and B the two B rows are not enforced; `AGENTS.md` says so in A and loses the sentence in B.

## Global constraints

- Every commit: conventional subject, `git commit -s`, and the `Co-Authored-By` trailer.
- Every file this plan creates starts with the two header lines, in the file's comment syntax (`//` for TypeScript, JavaScript and `tsconfig.json`; `#` for dot-files; an HTML comment before `<script>` in `.svelte` and before the doctype in `app.html`; a block comment in CSS). Three files cannot carry a comment and go without: `package.json`, `messages/en.json`, `project.inlang/settings.json`; `package-lock.json` is generated.

  ```
  SPDX-FileCopyrightText: 2026 Peter van Liesdonk
  SPDX-License-Identifier: MIT
  ```

- Coverage floors: 90 % of statements and 80 % of branches in total; 90 % on changed lines. Never lowered. Everything the project writes in `client/` counts; only Paraglide's output is left out.
- Every test carries exactly one of `small`, `medium`, `large`, as a Vitest tag. A test that renders a component is `medium`.
- Complexity limits, as on the server: cyclomatic complexity 10, 5 parameters, 50 statements.
- `client/src/lib/domain/` imports no Svelte, no SvelteKit and no browser-only API. The checker is #19; this plan only keeps to it.
- Text shown to users comes from `client/messages/en.json`, never from a literal in a component.
- No product behaviour: no API call (the generated client is #18), no browser test (#21), no image (#20).
- The spike is evidence, not source: write each piece test-first in the repository and redo every "seen failing" proof there. Record each proof (the change, the command, the message) for the pull-request body.
- Import project modules as `#lib/...` with the file extension (`#lib/domain/purse.ts`); `$lib` is the legacy alias.

Facts established by two throwaway spikes on 13 December 2026 (Node 26.13.0, npm 12.2.2, `sv` 1.10.0, SvelteKit 3.5.2, Svelte 5.61.0, Vite 8.4.2, Vitest 5.1.2, ESLint 10.17.0, typescript-eslint 8.75.0, TypeScript 6.0.3, Paraglide JS 3.5.1), which the executor should rely on:

- SvelteKit 3 has no `svelte.config.js`: adapter and compiler options go into `sveltekit({...})` in `vite.config.ts`.
- `sv create` with `vitest="usages:component"` scaffolds Vitest browser mode with Playwright. Use `usages:unit` and add jsdom by hand.
- Component tests need `svelteTesting()` from `@testing-library/svelte/vite` (it sets the `browser` resolve condition and cleans the DOM between tests) and `// @vitest-environment jsdom` at the top of the test file.
- The Paraglide add-on loads its two inlang plugins from `cdn.jsdelivr.net`; offline, compile and build then exit 0 with an empty catalogue. With the plugins installed from npm and `modules` pointing at `./node_modules/...`, every gate passes with the network cut off, and no command opens a connection.
- The add-on's `hooks.ts`, `hooks.server.ts` and `%paraglide.lang%` do nothing in a static build: remove them, hard-code `lang="en"`, and use `strategy: ['baseLocale']`.
- ESLint and svelte-check need both `svelte-kit sync` and the compiled catalogue; Vitest and `vite build` write them themselves. With `ignore-scripts=true` in `.npmrc`, `npm run <script>` still runs, `pre`/`post` scripts and `prepare` do not.
- Vitest refuses an unknown tag at collection when `strictTags` is on; an untagged test passes natively.
- Vitest's threshold comparison floors the percentage to two decimals and fails on `<`: 22499/25000 statements is reported as 89.99 % and fails a floor of 90.
- Vitest leaves test files, setup files and its config file out of coverage, whatever `include` says.
- The cobertura report names files relative to `client/` by default; diff-cover from the repository root then prints "No lines with coverage information" and exits 0. With `['cobertura', { projectRoot: '..' }]` the names are `client/src/...` and diff-cover works.
- Under a coding agent Vitest picks the `minimal` reporter; pass `--reporter=default` when the output is read by a test.
- `mergeConfig` concatenates `test.include`. A second Vitest config that must run other files spreads the base options instead.
- With the client present, `make lint`, `make types` and `make coverage` at the root see nothing under `client/`, except that mypy would read a `.py` file in `client/build/` or `client/coverage/`.
- A test run with a failing test writes no coverage report (`coverage.reportOnFailure` is `false`); a run that only misses a threshold does write it.
- The build with `fallback: '200.html'` and no prerendered page writes `200.html`, `_app/` and `robots.txt`, with or without `ssr = false`. Without `fallback` the build itself fails with `Encountered dynamic routes`.
- `"imports": { "#lib/*": "./src/lib/*" }` alone is enough; `'src/**/*.{ts,js,svelte}'` in coverage `include` does not bring Paraglide's output in while the `exclude` names it; `<svelte:head><title>` sets `document.title` under jsdom; a fixture with an undeclared tag passes lint and svelte-check.
- `actions/setup-node` v7.2.0 is commit `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`; its `node-version-file` is resolved from the repository root.

Not run in either spike, so a mismatch here is the plan's, not the executor's: `expect.requireAssertions` failing an empty test (Task 2, Step 6), and the split of the warnings check into `WarningWatch` and a setup file (Task 8); the spike had it as one setup file that worked.

## Review focus

Inputs the spec implies and a person would meet; each has a test or a gate in the task named.

1. **A purse change keyed `__proto__` or `constructor`** (a denomination code is free text from JSON): the totals carry it as an ordinary key and no prototype is touched. Task 2.
2. **Amounts that are each safe but add up past the safe-integer range**: `purseTotals` throws `RangeError` instead of returning an inexact sum. Task 2.
3. **A deep link or a reload on any path**: the build contains the fallback page `200.html`, and nothing is rendered on a server. Task 1 (build gate), Task 3 (`ssr` pinned). Serving it is #20.
4. **A literal sentence typed into a component**, in an element or in `alt`, `title`, `placeholder`, `aria-label`: lint fails. Task 1. A string built in `<script>` is not seen; an issue is filed in Task 5.
5. **A coverage report whose paths stop matching the repository**: the changed-line check would pass on nothing, so the `make` target refuses a report that names no `client/src/` file. Task 4.

---

## Pull request A

### Task 1: Toolchain with its static gates

**Files:**
- Create: `client/` (scaffolded, then pruned), with `package.json`, `package-lock.json`, `.npmrc`, `.node-version`, `.gitignore`, `.prettierignore`, `prettier.config.js`, `eslint.config.js`, `tsconfig.json`, `vite.config.ts`, `project.inlang/settings.json`, `messages/en.json`, `src/app.html`, `src/app.d.ts`, `src/app.css`, `src/routes/+layout.svelte`, `src/routes/+page.svelte`, `static/robots.txt`
- Modify: `Makefile`, `pyproject.toml` (`[tool.mypy]`)

**Interfaces:**
- Produces: npm scripts `generate`, `lint`, `format`, `check`, `build`, `dev`, `preview`; make targets `install-server`, `install-client`, `lint-server`, `lint-client`, `types-server`, `types-client`, `build-client`, and the aggregates `install`, `lint`, `format`, `types`.

- [ ] **Step 1: Scaffold**

  Run from the repository root:

  ```bash
  npx sv@1.10.0 create client --template minimal --types ts \
    --add eslint prettier vitest="usages:unit" paraglide="languageTags:en+demo:no" \
    sveltekit-adapter="adapter:static" --install npm
  ```

  Expected: exit 0, `client/package-lock.json` exists.

- [ ] **Step 2: Prune and settle the scaffold**

  - Delete `client/README.md`, `client/.vscode/`, `client/src/lib/assets/favicon.svg` (the Svelte logo cannot carry this project's copyright line), `client/src/lib/index.ts`, `client/src/hooks.ts`, `client/src/hooks.server.ts`, and any demo test the add-ons wrote.
  - `package.json`: `"name": "rpg-tracker-client"`, `"version": "0.0.0"`, `"private": true`, `"license": "MIT"`, `"engines": { "node": ">=26" }`, `"imports": { "#lib/*": "./src/lib/*" }`. No `prepare` script.
  - Scripts:

    ```json
    "generate": "svelte-kit sync && paraglide-js compile --project ./project.inlang --outdir ./src/lib/paraglide --strategy baseLocale --silent",
    "format": "prettier --write .",
    "lint": "npm run generate && prettier --check . && eslint --max-warnings=0 .",
    "check": "npm run generate && svelte-check --tsconfig ./tsconfig.json --fail-on-warnings",
    "build": "vite build", "dev": "vite dev", "preview": "vite preview"
    ```

  - `.npmrc`: `engine-strict=true` and `ignore-scripts=true`. `.node-version`: `26`.
  - `npm install --save-dev @inlang/plugin-message-format @inlang/plugin-m-function-matcher`; `project.inlang/settings.json` lists `./node_modules/@inlang/plugin-message-format/dist/index.js` and `./node_modules/@inlang/plugin-m-function-matcher/dist/index.js` as `modules`, with `"baseLocale": "en"`, `"locales": ["en"]`.
  - `vite.config.ts`: `sveltekit({ compilerOptions: <the scaffold's runes option>, adapter: adapter({ fallback: '200.html' }) })` and `paraglideVitePlugin({ project: './project.inlang', outdir: './src/lib/paraglide', strategy: ['baseLocale'], emitTsDeclarations: true })`. No `test` block yet.
  - `tsconfig.json` adds to the scaffold's `strict`: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `noImplicitReturns`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`, `noUnusedLocals`, `noUnusedParameters`, `noUncheckedSideEffectImports`, `erasableSyntaxOnly` (all `true`), `allowUnreachableCode` and `allowUnusedLabels` (`false`); `include` is `["src", "tests", "vite.config.ts", "eslint.config.js", "prettier.config.js"]`.
  - `eslint.config.js`: replace `recommendedTypeChecked` by `ts.configs.strictTypeChecked` and `ts.configs.stylisticTypeChecked`; add the rules `complexity` 10, `max-params` 5, `max-statements` 50 (all `error`); and add, for `**/*.svelte` only:

    ```js
    const fromCatalogue =
    	'Text for the user must come from the message catalogue: use {m.some_message()}.';
    // ...
    'no-restricted-syntax': [
    	'error',
    	{
    		selector: ':not(SvelteStyleElement, SvelteScriptElement) > SvelteText[value=/\\p{L}/u]',
    		message: fromCatalogue
    	},
    	{
    		selector:
    			'SvelteAttribute[key.name=/^(alt|title|placeholder|label|aria-(label|description|placeholder|roledescription|valuetext))$/] > SvelteLiteral[value=/\\p{L}/u]',
    		message: fromCatalogue
    	}
    ]
    ```

  - `src/app.html`: `<html lang="en" dir="ltr">`, no `%paraglide.lang%`.
  - `src/routes/+layout.svelte`: imports `../app.css`, renders `children`. `src/routes/+page.svelte`: header comment only, no markup (the page arrives test-first in Task 3).
  - `messages/en.json`: the `$schema` line and no messages yet.
  - `static/robots.txt`: `User-agent: *` and `Disallow: /` (a private notebook is not for crawlers; the scaffold's default allows everything).
  - `.gitignore`: `node_modules`, `/.svelte-kit`, `/build`, `/coverage`, `src/lib/paraglide`, `project.inlang/cache/`, `vite.config.*.timestamp-*`, `.env`, `.env.*`.
  - Headers on every file that can carry one.

- [ ] **Step 3: Makefile**

  Split each gate by side and keep the aggregate names. Add `.NOTPARALLEL:` with the reason (two client targets write the same generated files).

  | Target | Recipe |
  |---|---|
  | `install-server` | `uv sync --locked` |
  | `install-client` | `cd client && npm ci`, then `cd client && npm run generate` (so an editor has the generated files) |
  | `lint-server`, `types-server` | the present `lint` and `types` recipes |
  | `lint-client` | `cd client && npm run lint` |
  | `types-client` | `cd client && npm run check` |
  | `format` | the present recipe, then `cd client && npm run format` |
  | `build-client` | `cd client && npm run build`, then `test -f client/build/200.html` |
  | `install`, `lint`, `types` | prerequisites only: the two sides |
  | `check` | `lint types coverage build-client` (`coverage` stays server-only until Task 4) |

- [ ] **Step 4: Run the gates green**

  Run: `make install && make lint && make types && make build-client`
  Expected: each exits 0; `client/build/200.html` exists.

- [ ] **Step 5: mypy follows `.gitignore`**

  Proof before: `mkdir -p client/build && echo 'x: int = "a"' > client/build/bad.py && make types-server`.
  Expected: FAIL naming `client/build/bad.py`.
  Then add `exclude_gitignore = true` to `[tool.mypy]`, with a comment that ruff already does this.
  Run: `make types-server`. Expected: PASS. Delete `client/build/bad.py`.

- [ ] **Step 6: See each static gate fail**

  One throwaway change each, reverted after; record command and message.

  | Gate | Throwaway change | Expected |
  |---|---|---|
  | `make lint-client` | an unused variable in a `.ts` file | `@typescript-eslint/no-unused-vars` |
  | `make lint-client` | `any` in a `<script lang="ts">` | `@typescript-eslint/no-explicit-any` |
  | `make lint-client` | a function with eleven `if`s | `complexity` |
  | `make lint-client` | `<h1>Hello</h1>` in `+page.svelte` | "Text for the user must come from the message catalogue" |
  | `make lint-client` | `<img alt="A map" src="x" />` | the same message |
  | `make lint-client` | a misindented `.svelte` file | Prettier names the file |
  | `make types-client` | `const n: number = 'a'` in a `.ts` and in a `.svelte` file | svelte-check exits 1, both named |
  | `make types-client` | an unused CSS selector in a component | exits 1 through `--fail-on-warnings` |
  | `make build-client` | `fallback` removed from the adapter | the build fails: `Encountered dynamic routes` |
  | `make build-client` | `fallback: 'index.html'` | the build passes and `test -f client/build/200.html` fails |
  | `make install-client` | a dependency added to `package.json` without `npm install` | `npm ci` refuses the lockfile |

- [ ] **Step 7: Commit**

  `build: add the SvelteKit client toolchain with lint, type and build gates`

- [ ] **Step 8: Gates pass from a fresh clone with the network cut off**

  Clone the branch to the scratchpad and run `make install` there, then `unshare -rn make lint-client types-client build-client`.
  Expected: each exits 0. (This is the proof that no gate depends on a lifecycle script or on a host other than the npm registry at install time.)

### Task 2: Test settings and the domain function

**Files:**
- Modify: `client/vite.config.ts`, `client/package.json`, `Makefile`
- Create: `client/src/lib/domain/purse.ts`
- Test: `client/src/lib/domain/purse.test.ts`

**Interfaces:**
- Produces: `purseTotals(changes: readonly Readonly<Record<string, number>>[]): Record<string, number>`; npm scripts `test`, `test:small`; make targets `test-server`, `test-client`, aggregate `test`.

- [ ] **Step 1: Vitest settings**

  In `vite.config.ts`, with `defineConfig` from `vitest/config`:

  ```ts
  test: {
  	include: ['src/**/*.test.ts'],
  	environment: 'node',
  	tags: [
  		{ name: 'small', description: 'One process, one thread: no sleep, subprocess, socket.' },
  		{ name: 'medium', description: 'One machine: threads, subprocesses, localhost, files.' },
  		{ name: 'large', description: 'A browser, or anything beyond one machine.' }
  	],
  	strictTags: true,
  	sequence: { shuffle: true },
  	testTimeout: 300_000,
  	expect: { requireAssertions: true }
  }
  ```

  Scripts: `"test": "vitest run"`, `"test:small": "vitest run --tags-filter=small"`. Makefile: `test-server` (the present `test` recipe), `test-client` (`cd client && npm test`), `test: test-server test-client`.

- [ ] **Step 2: Write the failing tests**

  `purse.test.ts`, one `describe('purseTotals', { tags: ['small'] }, ...)`:

  ```ts
  expect(purseTotals([])).toEqual({});
  expect(purseTotals([{ gp: 12 }, { gp: 30 }])).toEqual({ gp: 42 });
  expect(purseTotals([{ gp: 12, sp: 5 }, { cp: 40 }])).toEqual({ gp: 12, sp: 5, cp: 40 });
  expect(purseTotals([{ gp: 12 }, { gp: -5 }])).toEqual({ gp: 7 });
  expect(purseTotals([{ gp: 5 }, { gp: -5 }])).toEqual({ gp: 0 });
  // each of 1.5, NaN, Infinity, 2 ** 53:
  expect(() => purseTotals([{ gp: 1 }, { gp: amount }])).toThrow(RangeError);
  // safe amounts, unsafe sum:
  expect(() => purseTotals([{ gp: Number.MAX_SAFE_INTEGER }, { gp: 1 }])).toThrow(RangeError);
  // a key from JSON that names a prototype member:
  const totals = purseTotals([JSON.parse('{"__proto__": 1, "constructor": 2}') as Record<string, number>]);
  expect(Object.entries(totals)).toEqual([['__proto__', 1], ['constructor', 2]]);
  expect(Object.getPrototypeOf(totals)).toBe(Object.prototype);
  ```

- [ ] **Step 3: Run to see them fail**

  Run: `make test-client`. Expected: FAIL, `purse.ts` cannot be resolved.

- [ ] **Step 4: Implement `purseTotals` in `client/src/lib/domain/purse.ts`**

  The product spec refuses a change that would make a total negative (provisional, a designer's call there). That rule belongs to the purse's own milestone: this function only adds up, and no test here says what a total below zero means.

  Sum per key in a `Map`, return `Object.fromEntries`. An amount or a running total that is not a safe integer throws; the `RangeError` message names the denomination and the offending value.

- [ ] **Step 5: Run to see them pass**

  Run: `make test-client && make lint-client && make types-client`. Expected: all pass; the first lines of the test run show `Running tests with seed`.

- [ ] **Step 6: See the settings fail**

  | Setting | Throwaway change | Expected |
  |---|---|---|
  | unknown tag | a test tagged `huge` | `The tag "huge" is not defined in the configuration`, exit 1 |
  | a failing test | change an expected total | exit 1, the test named |
  | no assertion | a test with an empty body | fails through `requireAssertions` |
  | order | `npx vitest run --sequence.seed=42` twice | the same order both times |
  | selection | `npm run test:small` | only tests tagged `small` run |

- [ ] **Step 7: Commit**

  `feat: add the purse totals rule to the client, with sized tests`

### Task 3: Message catalogue, page and component tests

**Files:**
- Modify: `client/vite.config.ts` (`svelteTesting()`), `client/package.json`, `client/messages/en.json`, `client/src/routes/+page.svelte`, `client/src/routes/+layout.svelte`
- Create: `client/src/routes/+layout.ts`
- Test: `client/src/routes/page.svelte.test.ts`, `client/src/routes/layout.svelte.test.ts`, `client/src/routes/layout.test.ts`

**Interfaces:**
- Consumes: `purseTotals` from Task 2.
- Produces: messages `app_title` ("Party notebook") and `purse_total` ("{amount} {denomination}"); `export const ssr = false` in `+layout.ts`.

- [ ] **Step 1: Component-test harness**

  `npm install --save-dev jsdom @testing-library/svelte`; add `svelteTesting()` to `plugins`.

- [ ] **Step 2: Write the failing tests**

  Each component test file starts with `// @vitest-environment jsdom` and tags its tests `medium`.

  ```ts
  // page.svelte.test.ts
  render(Page);
  const heading = screen.getByRole('heading', { level: 1 });
  expect(heading.textContent).toBe('Party notebook');
  expect(heading.textContent).toBe(m.app_title());
  // second test
  render(Page);
  expect(screen.getAllByRole('listitem').map((item) => item.textContent)).toEqual(['9 gp', '5 sp', '40 cp']);

  // layout.svelte.test.ts
  const children = createRawSnippet(() => ({ render: () => '<p>the page</p>' }));
  render(Layout, { data: {}, params: {}, children });
  expect(screen.getByText('the page')).toBeDefined();
  expect(document.title).toBe('Party notebook');

  // layout.test.ts, tagged small: pins the design's single-page decision (section 7, section 12)
  expect(ssr).toBe(false);
  ```

- [ ] **Step 3: Run to see them fail**

  Run: `make test-client`. Expected: FAIL: no heading, no list items, no title, `+layout.ts` missing.

- [ ] **Step 4: Implement**

  - `messages/en.json`: `app_title`, `purse_total`.
  - `+page.svelte`: `<h1>{m.app_title()}</h1>` and a keyed `{#each}` over `Object.entries(purseTotals([{ gp: 12, sp: 5 }, { gp: -3, cp: 40 }]))`, one `<li>{m.purse_total({ amount, denomination })}</li>` each. The example is a constant in `<script>`, marked as standing in until the page has data.
  - `+layout.svelte`: `<svelte:head><title>{m.app_title()}</title></svelte:head>`.
  - `+layout.ts`: `export const ssr = false;` with a comment that the build is a single-page app behind a fallback page.
  - Run `svelte-autofixer` on both `.svelte` files.

- [ ] **Step 5: Run to see them pass**

  Run: `make test-client && make lint-client && make types-client && make build-client`. Expected: all pass, no warning in the test output; `client/build/` holds `200.html` and no `index.html`.

- [ ] **Step 6: Commit**

  `feat: show the purse example on a page with text from the message catalogue`

### Task 4: Coverage floors

**Files:**
- Modify: `client/vite.config.ts`, `client/package.json`, `Makefile`

**Interfaces:**
- Produces: npm script `test:coverage`; report `client/coverage/cobertura-coverage.xml` with file names `client/src/...`; make targets `coverage-server`, `coverage-client`, aggregate `coverage`.

- [ ] **Step 1: Coverage settings**

  `npm install --save-dev @vitest/coverage-v8` if the scaffold did not.

  ```ts
  coverage: {
  	provider: 'v8',
  	include: ['src/**/*.{ts,js,svelte}'],
  	exclude: ['src/lib/paraglide/**', '**/*.d.ts'],
  	reporter: ['text', ['cobertura', { projectRoot: '..' }]],
  	reportsDirectory: './coverage',
  	thresholds: { statements: 90, branches: 80 }
  }
  ```

  Script: `"test:coverage": "vitest run --coverage --tags-filter='!large'"`. (Changed after the review of pull request A: `'small or medium'` left a test without a size out of the only test run in `make check`.)

- [ ] **Step 2: Makefile**

  `coverage-server` is the present `coverage` recipe (prerequisite `test-server`). `coverage-client` is one recipe line, so that a missed total floor does not stop the changed-line check from naming its own failure:

  ```make
  coverage-client: ## Hold the client's coverage floors: statements, branches and changed lines
  	@total=0; changed=0; \
  	report=client/coverage/cobertura-coverage.xml; \
  	(cd client && npm run test:coverage) || total=$$?; \
  	if [ ! -f $$report ]; then \
  	  echo "coverage-client: no coverage report was written (a test failed), so the changed-line floor was not checked" >&2; changed=1; \
  	elif ! grep -q 'filename="client/src/' $$report; then \
  	  echo "coverage-client: the report names no file as client/src/..., so the changed-line check would see nothing" >&2; changed=1; \
  	else \
  	  uv run diff-cover $$report --compare-branch=origin/main --fail-under=90 || changed=$$?; \
  	fi; \
  	[ $$total -eq 0 ] && [ $$changed -eq 0 ]
  ```

  `coverage: coverage-server coverage-client`. `check: lint types coverage build-client`.

- [ ] **Step 3: Run green**

  Run: `make check`. Expected: exit 0; diff-cover lists `client/src/lib/domain/purse.ts`, `client/src/routes/+page.svelte` and `+layout.ts`.

- [ ] **Step 4: See each floor fail**

  Each from the repository root with `make coverage-client`; commit the throwaway change locally for the changed-line cases and drop the commit after.

  | Floor | Throwaway change | Expected |
  |---|---|---|
  | statements | a new untested module with enough statements | `Coverage for statements (N%) does not meet global threshold (90%)`, exit non-zero |
  | branches | untested `if` branches in a tested function, statements kept above 90 | `Coverage for branches (N%) does not meet global threshold (80%)` |
  | a file no test imports | a new `src/lib/unused.ts` | listed at 0 % in the text report |
  | changed lines | a long untested function added to `purse.ts` | diff-cover: `Failure. Coverage is below 90%.`, naming `client/src/lib/domain/purse.ts` |
  | report paths | `projectRoot` removed from the reporter | "the report names no file as client/src/..." |
  | a failing test | an expected total changed | the test named, then "no coverage report was written (a test failed)"; no message about report paths |

  Note for the pull-request body: until `client/` is on `main`, every client line counts as changed, so a small untested addition is diluted; the changed-line floor bites from the next pull request on.

- [ ] **Step 5: Commit**

  `build: hold the coverage floors on the client`

### Task 5: CI, instructions and the pull request

**Files:**
- Modify: `.github/workflows/ci.yml`, `AGENTS.md`, `README.md`

- [ ] **Step 1: CI jobs**

  Confirm the pin first: `git ls-remote --tags https://github.com/actions/setup-node | grep -E 'v7\.2\.0'` shows `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`; if a newer release exists, use its commit and tag comment.

  | Job id | Name | Sets up | Runs |
  |---|---|---|---|
  | `lint-server` | Lint (server) | uv | `make install-server`, `make lint-server` |
  | `types-server` | Types (server) | uv | `make install-server`, `make types-server` |
  | `coverage-server` | Tests and coverage (server) | uv, `fetch-depth: 0` | `make install-server`, `make coverage-server` |
  | `lint-client` | Lint (client) | Node | `make install-client`, `make lint-client` |
  | `types-client` | Types (client) | Node | `make install-client`, `make types-client` |
  | `coverage-client` | Tests and coverage (client) | uv and Node, `fetch-depth: 0` | `make install`, `make coverage-client` |
  | `build-client` | Build (client) | Node | `make install-client`, `make build-client` |

  Node comes from `actions/setup-node@<commit>  # v7.2.0` with `node-version-file: client/.node-version`. `ci-success` needs all seven. Update the header comment.

  Run: `uvx zizmor .github/workflows/ci.yml` and `actionlint`. Expected: no findings.

- [ ] **Step 2: `AGENTS.md`**

  Load `writing-agent-instructions` first. Changes:
  - Intro: the client slice exists in `client/`; the container image does not yet.
  - Conventions, three new lines: write and review `.svelte` files with the Svelte plugin's autofixer; code under `client/src/lib/domain/` imports no Svelte, SvelteKit or browser-only API; text shown to users comes from `client/messages/en.json`.
  - Conventions: after `npm install <package>` in `client/`, commit `package-lock.json`.
  - Testing: one section for both sides. Client lines: sizes are Vitest tags (`{ tags: ['small'] }`), an unknown tag fails; component tests start with `// @vitest-environment jsdom`, are `medium`, and render through `@testing-library/svelte`; fakes go in `client/tests/fakes/`; random order with `--sequence.seed=N`; timeout 300 s; floors through Vitest thresholds and `make coverage-client`; "not yet enforced, arrives with the second part of #17: a test without a size, the small-test rules, warnings logged by a test".
  - CI line: one job per `make` target and side.

- [ ] **Step 3: `README.md`**

  Development needs uv, `make`, Node 26 and npm. `make install`, `make check`; the client's dev server is `npm --prefix client run dev`.

- [ ] **Step 4: Fresh-clone check**

  Clone the branch to the scratchpad; `make install && make check`. Expected: exit 0.

- [ ] **Step 5: File what this pull request leaves out, before opening it**

  New issues, each in the milestone it belongs to, written with `github-issues:writing-issues` as observations:
  - the complexity limit does not count logic in a component's markup (twelve `{#if}` blocks pass);
  - the catalogue rule does not see a string built in `<script>` or an attribute outside its list;
  - no favicon is served.

  Notes added to existing issues: #18 (the page shows a fixed example until the generated client exists; the dev server has no proxy to the API), #19 (the domain rule on the client is a convention; `svelteTesting()` puts the browser resolve condition on Node tests too), #24 (the client's report is Cobertura at `client/coverage/`; SonarQube reads LCOV for TypeScript), #25 (`npm audit` is not a gate), #26 (three JSON files cannot carry the header), #28 (npm packages, the Node version file and `actions/setup-node` need update rules).

- [ ] **Step 6: Commit, push, open the pull request**

  `ci: run the client's gates under CI Success` and `docs: record the client's commands and conventions`. Body per `github-issues:writing-issues`: what changes, why this way (npm, tags over projects, jsdom over browser mode, plugins from npm not a CDN, `ignore-scripts`), where to look first (`eslint.config.js` selectors, the `coverage-client` recipe), what it does not do with issue numbers, what was run with every "seen failing" proof. "Part of #17".

- [ ] **Step 7: See CI fail once**

  Push a throwaway commit that breaks `lint-client`; expected: `Lint (client)` and `CI Success` fail. Revert with a second commit; expected: all green.

---

## Pull request B

### Task 6: Every test carries one size

**Files:**
- Create: `client/tests/support/size-runner.ts`, `client/tests/support/fixtures/wiring.config.ts`, `client/tests/support/fixtures/{clean,unsized,two-sizes,unknown-tag}.fixture.ts`
- Modify: `client/vite.config.ts` (`runner`, `include`, coverage `include`/`exclude`)
- Test: `client/tests/support/size-runner.test.ts`, `client/tests/support/wiring.test.ts`

**Interfaces:**
- Produces:
  - `SIZES: readonly string[]`
  - `interface CollectedTask { name: string; fullTestName?: string; tags?: readonly string[]; tasks?: readonly CollectedTask[] }`, `interface CollectedFile { name: string; tasks: readonly CollectedTask[] }`
  - `unsized(file: CollectedFile): string[]`, `checkSizes(files: readonly CollectedFile[]): void`
  - `export default class SizeRunner extends TestRunner` whose `onCollected` calls `checkSizes`
  - in `wiring.test.ts`: `runFixture(name: string): Promise<{ status: number | string; output: string }>`, used by Tasks 7 and 8.

- [ ] **Step 1: Write the failing unit tests** (`size-runner.test.ts`, tagged `small`)

  | Input (a file `a.test.ts` with one test `adds`) | `unsized` returns |
  |---|---|
  | tags `['small']`, `['medium']`, `['large']`, `['slow', 'small']` | `[]` |
  | no `tags`, `tags: []`, `tags: ['slow']` | `['a.test.ts > adds: no size tag']` |
  | `tags: ['small', 'medium']` | `['a.test.ts > adds: several size tags (small, medium)']` |
  | untagged test two suites deep, `fullTestName: 'purse > totals > adds'`, beside a sized one | `['a.test.ts > purse > totals > adds: no size tag']` |

  `checkSizes` passes for sized files and an empty file, and throws for two bad files with exactly:

  ```
  every test must carry exactly one of the tags small, medium, large:
    - a.test.ts > adds: no size tag
    - b.test.ts > subtracts: several size tags (small, large)
  ```

- [ ] **Step 2: Write the failing wiring tests** (`wiring.test.ts`, tagged `medium`)

  `runFixture` starts `process.execPath` with `[node_modules/vitest/vitest.mjs, 'run', '--config=tests/support/fixtures/wiring.config.ts', '--reporter=default', '--coverage.enabled=false', 'tests/support/fixtures/<name>.fixture.ts']`, `cwd` the client directory, the environment without `VITEST*` and with `NO_COLOR=1`, a 120 s limit. Each test asserts the message first, then the status.

  | Fixture | A test that | Expected output contains | Status |
  |---|---|---|---|
  | `clean` | is tagged `small` and asserts `1 + 1` | matches `/Tests {2}1 passed \(1\)/` | 0 |
  | `unsized` | has no tag | `- tests/support/fixtures/unsized.fixture.ts > has no size: no size tag` | 1 |
  | `two-sizes` | is tagged `small` and `medium` | `several size tags (small, medium)` | 1 |
  | `unknown-tag` | is tagged `huge` | `The tag "huge" is not defined in the configuration` | 1 |

  `wiring.config.ts` spreads the project's test options and replaces `include`, with no Vite plugins:

  ```ts
  export default defineConfig({
  	test: { ...base.test, include: ['tests/support/fixtures/*.fixture.ts'] }
  });
  ```

- [ ] **Step 3: Run to see them fail**

  Set `include: ['src/**/*.test.ts', 'tests/**/*.test.ts']` first. Run: `make test-client`.
  Expected: FAIL: `size-runner.ts` missing; `unsized` and `two-sizes` exit 0 where 1 is expected; `clean` and `unknown-tag` pass already.

- [ ] **Step 4: Implement `size-runner.ts` and set `runner: './tests/support/size-runner.ts'`**

  Coverage: `include` gains `'tests/support/**/*.ts'`, `exclude` gains `'tests/support/fixtures/**'`.

- [ ] **Step 5: Run to see them pass**

  Run: `make check`. Expected: exit 0.

- [ ] **Step 6: Prove the wiring tests watch the wiring**

  Remove `runner` from `vite.config.ts`; run `make test-client`. Expected: the `unsized` and `two-sizes` tests fail. Put it back.
  Point `--config` at a missing file; expected: all four fail (the message is asserted, not only the status). Put it back.

- [ ] **Step 7: Commit**

  `test: fail a client test that does not carry exactly one size`

### Task 7: The small-test guard

**Files:**
- Create: `client/tests/support/small-guard.ts`, `client/tests/support/small-guard.setup.ts`, `client/tests/support/fixtures/small-timer.fixture.ts`
- Modify: `client/vite.config.ts` (`setupFiles`)
- Test: `client/tests/support/small-guard.test.ts`, `client/tests/support/wiring.test.ts`

**Interfaces:**
- Consumes: `runFixture` from Task 6.
- Produces:
  - `class SmallTestViolation extends Error` with message `small test <action>; mark the test medium, or use a test double`
  - `class SmallGuard { install(): void; uninstall(): SmallTestViolation[] }`: state per instance
  - `isLocalPipe(args: readonly unknown[]): boolean`
  - `assertReported(violations: readonly SmallTestViolation[], errors: readonly { readonly message: string }[] | undefined): void`
  - `small-guard.setup.ts`: `beforeEach` installs for a task tagged `small`; `afterEach` calls `assertReported(guard.uninstall(), task.result?.errors)`.

- [ ] **Step 1: Write the failing unit tests** (`small-guard.test.ts`)

  `describe('SmallGuard', { tags: ['medium'] })`: medium because the setup file leaves a medium test alone, so only the guard under test is in place. Each case installs its own guard, performs the action in `try`, uninstalls, and asserts that the thrown error is a `SmallTestViolation` with the message below and that `uninstall()` returned exactly it.

  | Action | `<action>` in the message |
  |---|---|
  | `setTimeout(() => undefined, 0)` | `waited on a real timer (setTimeout)` |
  | `spawn(process.execPath, ['--version'])` | `started a child process (child_process.spawn)` |
  | `fetch('http://127.0.0.1:59999/')` | `opened a network socket (fetch)` |
  | `net.connect(59999, '127.0.0.1')` | `opened a network socket (net.Socket.connect)` |
  | `net.createServer().listen(0, '127.0.0.1')` | `opened a listening network socket (net.Server.listen)` |
  | `new Worker(new URL(import.meta.url))` | `started a thread (worker_threads.Worker)` |

  Further `medium` cases: every replaced call (`globalThis.setTimeout`, `setInterval`, `fetch`, `timersPromises.setTimeout`, `childProcess.spawn`, `spawnSync`, the named imports `spawn` and `Worker`, `net.Socket.prototype.connect`, `net.Server.prototype.listen`, `dgram.createSocket`) differs while installed and is identical to before after `uninstall()`; fake timers left on are taken away by `uninstall()` and the calls are restored; `uninstall()` returns `[]` when nothing was refused; a server listening on, and a client connecting to, a pipe path in a temporary directory work while installed.

  `describe('isLocalPipe', { tags: ['small'] })`: `['/run/app.sock']`, `[{ path: '/run/app.sock' }]`, `[[{ path: '/run/app.sock' }, null]]` are `true`; `[8080]`, `['8080']`, `[{ port: 8080, host: 'localhost' }]`, `[{ port: 80, path: null }]`, `[{ path: '' }]`, `[]` are `false`.

  `describe('assertReported', { tags: ['small'] })`: no violations passes; a violation that is among `errors` passes; a violation with `errors` undefined, or with only another error, throws `the code under test caught the guard's error, but a small test opened a network socket (fetch); mark the test medium, or use a test double`.

- [ ] **Step 2: Write the failing wiring test**

  Fixture `small-timer`: a `small` test that awaits `setTimeout(resolve, 1)`. Expected output contains `SmallTestViolation: small test waited on a real timer (setTimeout); mark the test medium, or use a test double`; status 1.

- [ ] **Step 3: Run to see them fail**

  Run: `make test-client`. Expected: FAIL: `small-guard.ts` missing; the `small-timer` run exits 0.

- [ ] **Step 4: Implement**

  What `install()` replaces, each with a function that records and throws a `SmallTestViolation`:
  - timers: `setTimeout` and `setInterval` on `globalThis`, `node:timers` and `node:timers/promises`; `scheduler.wait`; `Atomics.wait`;
  - processes: `ChildProcess.prototype.spawn` (so a reference to `spawn`, `exec`, `execFile` or `fork` taken earlier is stopped too), the seven starters on `node:child_process` including the three `*Sync` ones;
  - sockets: `net.Socket.prototype.connect` and `net.Server.prototype.listen`, each letting a local pipe through; `dgram.createSocket`; `fetch`;
  - threads: `worker_threads.Worker`.

  After replacing and after restoring, call `syncBuiltinESMExports()` so named imports see the change. `uninstall()` first leaves fake timers (they remember the replaced functions as the real ones). The module calls `vi.isFakeTimers()` once at load, because Vitest probes the real `setTimeout` when it first builds its fake-timer machinery. The file's header comment lists the blind spots below.

  Add `'./tests/support/small-guard.setup.ts'` to `setupFiles`.

- [ ] **Step 5: Run to see them pass**

  Run: `make check`. Expected: exit 0; `small-guard.ts` above 90 % statements and 80 % branches in the text report.

- [ ] **Step 6: Prove the wiring test watches the wiring**

  Remove the setup file from `setupFiles`; expected: the `small-timer` test fails. Put it back.

- [ ] **Step 7: Commit**

  `test: fail a small client test that sleeps, spawns, threads or opens a socket`

### Task 8: Warnings fail a test, and the record

**Files:**
- Create: `client/tests/support/no-warnings.ts`, `client/tests/support/no-warnings.setup.ts`, `client/tests/support/fixtures/warns.fixture.ts`
- Modify: `client/vite.config.ts` (`setupFiles`), `AGENTS.md`
- Test: `client/tests/support/no-warnings.test.ts`, `client/tests/support/wiring.test.ts`

**Interfaces:**
- Consumes: `runFixture` from Task 6.
- Produces:
  - `type WatchedConsole = Pick<Console, 'warn' | 'error'>`
  - `interface WarningSource { on(event: 'warning', listener: (warning: Error) => void): unknown; off(event: 'warning', listener: (warning: Error) => void): unknown }`: `process` and an `EventEmitter` both fit
  - `class WarningWatch { constructor(target?: WatchedConsole, source?: WarningSource); start(): void; stop(): string[] }`: defaults `console` and `process`
  - `assertQuiet(logged: readonly string[]): void`
  - `no-warnings.setup.ts`: `beforeEach` starts a watch; `afterEach` calls `assertQuiet(watch.stop())`.

- [ ] **Step 1: Write the failing unit tests** (`no-warnings.test.ts`, tagged `small`)

  Each uses a hand-made console (two plain functions that push their arguments onto an array; not `vi.fn()`, so that "is a mock" can be told apart) and a `node:events` `EventEmitter` as the source, so nothing reaches the real console.

  | Between `start()` and `stop()` | `stop()` returns | Also |
  |---|---|---|
  | nothing | `[]` | |
  | `target.warn('low on %s', 'coins')` | `['console.warn: low on coins']` | the original `warn` was called with the same arguments |
  | `target.error(new Error('boom'))` | one line starting `console.error: Error: boom` | |
  | `source.emit('warning', Object.assign(new Error('old call'), { name: 'DeprecationWarning' }))` | `['process warning: DeprecationWarning: old call']` | |
  | `vi.spyOn(target, 'warn').mockImplementation(() => undefined)`, then `target.warn('expected')` | `[]` | after `stop()`, `target.warn` is the original function again and `vi.isMockFunction(target.warn)` is `false` |

  After `stop()`: `target.warn` and `target.error` are the originals, and `source.listenerCount('warning')` is 0.

  `assertQuiet([])` passes; `assertQuiet(['console.warn: a', 'console.error: b'])` throws exactly:

  ```
  the test logged 2 warning(s) or error(s); fix the cause, or expect it with a spy:
    - console.warn: a
    - console.error: b
  ```

- [ ] **Step 2: Write the failing wiring test**

  Fixture `warns`: a `small` test that calls `console.warn('the fixture warns')`. Expected output contains `the test logged 1 warning(s) or error(s); fix the cause, or expect it with a spy:` and `- console.warn: the fixture warns`; status 1.

- [ ] **Step 3: Run to see them fail**

  Run: `make test-client`. Expected: FAIL: `no-warnings.ts` missing; the `warns` run exits 0.

- [ ] **Step 4: Implement, and add the setup file to `setupFiles`**

  Lines are formatted with `node:util`'s `format`. `stop()` restores a mock the test left on a watched method before putting the original back.

- [ ] **Step 5: Run to see them pass**

  Run: `make check`. Expected: exit 0. Then five runs with `--sequence.seed=1` to `5`; expected: the same counts each time.

- [ ] **Step 6: Prove the wiring test watches the wiring, and a real Svelte warning fails**

  Remove the setup file from `setupFiles`; expected: the `warns` test fails. Put it back.
  Throwaway component test that triggers a Svelte runtime warning (compare a `$state` proxy with its source object: `state_proxy_equality_mismatch`); expected: the test fails with the warning's text. Delete it.

- [ ] **Step 7: `AGENTS.md`**

  Testing section, in place: drop the "not yet enforced" sentence; a client test must carry exactly one size; `client/tests/support/` holds the size check, the small-test guard and the warnings check, tested by `wiring.test.ts`; a test that expects a warning spies on the console method; the guard does not see: disk access, a reference to `spawnSync`, `Worker` or `setTimeout` taken before the test, module top level and `beforeAll`, work put off until after the test, DNS queries, `setImmediate`, busy loops, tests run with `test.concurrent`; Svelte compile warnings fail `make types-client`, not the tests.

- [ ] **Step 8: Fresh-clone check, final review, pull request**

  `make install && make check` on a fresh clone; expected: exit 0. Body per `github-issues:writing-issues`, with the wiring proofs of Tasks 6 to 8. "Closes #17".
