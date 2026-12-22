# An audit of the tests against the writing-tests skill

Status: agent-authored, 22 December 2026, for [#407](https://github.com/pvliesdonk/whatshisname/issues/407), measured at 1fbb528. A finding, not a decision: each group worth fixing has a `decay` issue of its own, where the owner decides what to do about it: sections 1 to 5, #423 to #427, and section 7, #108, filed before.

The yardstick is this repository's [`writing-tests` skill](../../../.agents/skills/writing-tests/SKILL.md) and the decisions in [testing](../../design/testing.md), with the reference pages they cite. A violation here breaks a sentence written there; each group names the skill's section and the reference section behind it. What the tests do that no written rule covers is listed at the end, apart from the violations.

## How the audit was done

- **Read:** the skill and `docs/design/testing.md` whole; the reference pages [test sizes and levels](../../design/reference/test-sizes-and-levels.md), [unit test design and doubles](../../design/reference/unit-test-design-and-doubles.md), [pytest test design](../../design/reference/pytest-test-design.md), [testing FastAPI in-process](../../design/reference/fastapi-in-process-tests.md), [component tests](../../design/reference/client-component-tests.md), [testing a SvelteKit single-page app](../../design/reference/sveltekit-static-testing.md), [Playwright browser tests](../../design/reference/playwright-browser-tests.md), and the testing sections of [the authentication building blocks](../../design/reference/python-web-auth-libraries.md#testing-the-login-without-a-login-service) and [the API client's generated types](../../design/reference/openapi-typescript-client.md#testing-the-client-against-the-description).
- **Every test file:** three subagents read every file in one area each (the server's `tests/`, the client's Vitest tests, `client/e2e/`), with the shared doubles and support (`tests/fakes/`, `tests/support/`, `client/tests/support/`), and reported candidates by rule. Each item on this page was then checked against the file at 1fbb528; candidates that did not hold are left out or listed as doubtful.
- **Ran:** the server suite (639 passed in 2.93 s, `-p no:randomly --durations`), its selection by size (539 small, 100 medium, none large), and the suite again with `WHATSHISNAME_CLIENT_DIR` and then `WHATSHISNAME_OIDC_ISSUER` set; the client's Vitest suite (377 passed, about 13 s of wall time, `--reporter=json`); `npx playwright test --list --reporter=json`, which starts no browser (298 runs: 149 tests in each of two projects).
- **Not run:** the browser tests. Their costs come from the Playwright page's [measurements](../../design/reference/playwright-browser-tests.md#this-repositorys-browser-tests-measured), made at 2158cff and 1b064bc; `git diff 2158cff HEAD -- client/e2e client/src client/playwright.config.ts` is empty, so they still describe these files. Those figures are summed test durations, not wall time.

## What the audit did not cover

- The assertions inside browser tests that also check something only a browser shows were not compared one by one with the Vitest tests (section 6 lists only whole tests).
- No mutation testing beyond one hand-made mutation: section 12's binding, removed in a scratch copy.
- CI's own timings, and the browser tests' durations per test outside `quality-floor.spec.ts`.
- Whether Authlib lets a test give it the time it checks an ID token against [unverified].
- The stand-ins in `client/tests/support/` (`dialog.ts`, `viewport.ts`) have no contract suite; their real counterparts exist only in a browser, so the rule has nothing to run them against here.

## Checked, no violation

- **Private attributes and patched helpers:** no test reads another unit's attribute whose name starts with `_`, and nothing patches a unit's own helpers; `monkeypatch.setattr` appears only on the standard library's `Path` (`tests/scripts/test_labels.py:148`, `tests/scripts/test_check_references.py:485` and `:555`), and `vi.mock` and `vi.spyOn` only on SvelteKit's modules, browser globals and the sample's campaign (see the last list).
- **Sleeps and fixed waits:** no `time.sleep`, `asyncio.sleep`, `page.waitForTimeout` or real `setTimeout` in a test; `test.setTimeout(20_000)` in `client/e2e/floor-checks.spec.ts:180` and `:198` is a bound. `tests/api/test_serve_process.py` (medium) waits on a queue with a deadline.
- **Missing size marks:** none. pytest fails collection without one (`require_size = true`), Vitest's `size-runner.ts` fails a run, and every Playwright test carries `@large` (section 7).
- **Fakes defined inside one test file:** none; the test-local doubles (`_Terminal` in `tests/scripts/test_check_self_review.py`, the `answering` helpers, the `run=` lambdas, `documentShowing` in `client/src/lib/login.test.ts`) are stubs and spies, which section 3 allows.
- **Leaked state:** environment variables go through `monkeypatch` and `vi.stubEnv`; every `vi.stubGlobal` has `vi.unstubAllGlobals()` in `afterEach`; the prototype stubs of section 5 are deleted in `afterEach`; no retries (`retries: 0`).

## The groups

| Section | Group | Count | Cost | Decay issue |
|---|---|---|---|---|
| 1 | The quality floor's combinations | 144 runs; 48 certain repeats per check, 48 conditional | about 167 s of 612.7 s summed, plus about 1 s certain | [#423](https://github.com/pvliesdonk/whatshisname/issues/423) |
| 2 | The fake login service has no contract suite | 1 fake, 45 test functions on it | risk: the login passes against a provider unlike Authelia | [#424](https://github.com/pvliesdonk/whatshisname/issues/424) |
| 3 | The client's fetch doubles are not checked against the description | 4 files | risk: answers keep an old shape after `make contract` | [#425](https://github.com/pvliesdonk/whatshisname/issues/425) |
| 4 | Tests that find or check elements by CSS class | 7 in components, 7 in browser tests | brittle under restyling | [#426](https://github.com/pvliesdonk/whatshisname/issues/426) |
| 5 | Stand-ins for what jsdom lacks, written in test files | 2 files, a third `matchMedia` | copies drift; each new screen test copies them | [#427](https://github.com/pvliesdonk/whatshisname/issues/427) |
| 6 | Browser tests of conditions a lower test already checks | 3 tests, 4 doubtful | about 4.5 s summed | not filed |
| 7 | Nothing checks the browser tests' size tag | 298 runs, all tagged | risk: an untagged test passes | [#108](https://github.com/pvliesdonk/whatshisname/issues/108) |
| 8 | Conditions the server tests check at two levels | 5 tests, 2 doubtful groups | a second failure per change | not filed |
| 9 | Size marks that do not match what a test does | 10 tests, 34 doubtful | one 0.55 s small test | not filed |
| 10 | Parametrized cases that repeat a branch | 32 stacked cases; 6 parametrizations of one branch | none measurable | not filed |
| 11 | Browser tests that read once instead of waiting | 2 places | doubtful flake risk | not filed |
| 12 | A component test that reads back what it wrote | 1 test | the binding it names is unchecked | not filed |

## 1. The quality floor's combinations

Decay issue: [#423](https://github.com/pvliesdonk/whatshisname/issues/423).

**Rule.** Skill, section 1: "Run a check again in another state, colour scheme, motion setting or engine only where its result can change with that factor"; [Playwright browser tests](../../design/reference/playwright-browser-tests.md), Combinations: published practice, and its table [Which check depends on which factor](../../design/reference/playwright-browser-tests.md#which-check-depends-on-which-factor). The skill and `testing.md` (The level a behaviour is tested at) leave which combinations `quality-floor.spec.ts` keeps undecided; this section is the input to that decision.

**Where.** `client/e2e/quality-floor.spec.ts:232-243` (19 states at phone width) and `:310-321` (5 at 1280 × 800) loop over the states and, inside, over `['light', 'dark']`; each scheme test runs all four checks: `smallTargets`, `smallFields`, `accessibilityProblems` and `focusWithoutRing`. `:245-252` and `:323-330` add a reduced-motion test per state (focus and movement). Both projects run every test: 24 states × 3 tests × 2 engines = 144 runs, 495.7 s of the suite's 612.7 s summed (80.9%).

| Repeat | Against the table | Runs | Summed cost (run 2) |
|---|---|---|---|
| Touch targets and field text in dark | Certain: the scheme column says "No" for both | 48 each | about 0.9 s (all 96 scheme tests: 1.0 s and 0.8 s) |
| Keyboard focus in dark | Conditional: the scheme can change one comparison only, a ring that differs from the unfocused look by colour alone | 48 | about 167 s (48 × 3.47 s average), 27% of the summed time |
| Field text and movement in WebKit | Doubtful: the engine column says "No difference observed" and "Not observed", not that it cannot change | 48 and 24 | under 1 s |

Justified by the table: axe in dark (contrast), focus under reduced motion (the ring is an animation's end state), and touch targets, axe and focus in both engines.

**What it costs.** The focus check is the cost: 333.0 s of the scheme tests' 426.7 s of timed steps, of which 318.7 s is `settled` waiting for the page's animations after each Tab press (the reference, run 3). Dropping focus from the dark tests would also drop the colour-only case in dark; no state fails that comparison in either scheme today, and m3-svelte's ring grows from 0 to 3 px, so its width alone tells focused from unfocused. Each new state adds six runs, two of them a focus check in dark (about 7 s). A pairwise set over state, engine, scheme and motion needs at least 48 runs against today's 144, and leaves three-way interactions unseen ([What follows for the combinations](../../design/reference/playwright-browser-tests.md#what-follows-for-the-combinations-a-derivation-not-a-decision)).

## 2. The fake login service has no contract suite

Decay issue: [#424](https://github.com/pvliesdonk/whatshisname/issues/424).

**Rule.** Skill, section 2: "When the shared fake does not exist yet, add it to `tests/fakes/` ... and run it through the real implementation's contract suite in the same PR"; `testing.md`, Test doubles: "Each shared fake passes the same contract suite as the real implementations". Behind them: [unit test design](../../design/reference/unit-test-design-and-doubles.md#test-doubles) (a fake "must have its own tests") and [test sizes and levels](../../design/reference/test-sizes-and-levels.md#integration-and-contract-tests) (contract tests run "against both the real implementation and the fake"). The skill's table and `testing.md` already record that this fake has none.

**Where.** `tests/fakes/oidc_provider.py`, whose docstring (lines 12-14) says "There is no real provider to run a contract suite against in a small test; what keeps the fake honest is Authlib's own client". Only `tests/api/test_oidc_login.py` uses the fake (45 test functions); `tests/support/login.py` imports its constants. No test exercises the fake on its own.

**What it costs.** Authlib checks what the client verifies (state, nonce, the ID token's signature and claims), not what the provider decides: which token requests it refuses and how, and what userinfo holds, are the fake's own guesses at Authelia ([the authentication building blocks](../../design/reference/python-web-auth-libraries.md#testing-the-login-without-a-login-service)). The login can pass all 45 and fail against Authelia.

**Beside it, not filed.** The fake's ID tokens take `iat` and `exp` from the real `time.time()` (`oidc_provider.py:151`), while the notebook's login sessions run on `FakeClock`. 25 of the 45 test functions log in, and are marked small; `testing.md` (Test sizes) says "A test that reads the real clock is medium too". Not filed: a token lives an hour, no test depends on the time, and a test of an expired token sets `exp` through `id_token_claims`. It is a second problem, so it would be an issue of its own if the owner wants it.

## 3. The client's fetch doubles are not checked against the description

Decay issue: [#425](https://github.com/pvliesdonk/whatshisname/issues/425).

**Rule.** Skill, section 2: a shared fake runs "through the real implementation's contract suite"; `testing.md`, Test doubles, as in section 2. The skill's table records the gap: "Its answers are not checked against `schema.ts`" ([the API client's generated types](../../design/reference/openapi-typescript-client.md#testing-the-client-against-the-description)).

**Where.** Each test writes the server's answers by hand: `client/src/lib/api/client.test.ts:10` (`answering`), `client/src/routes/page.test.ts:20-26` and `:41`, and through a stubbed global `fetch` `client/src/routes/layout.svelte.test.ts:75` and `:90` and `client/src/routes/page.svelte.test.ts:181` and `:206`. No double is shared between the four files.

**What it costs.** `Response.json` takes `any`, so `tsc` accepts any body; the reference shows a double answering `{ name: 42, versoin: true }` passing `tsc --strict`. Every body written today matches `User` and `VersionInfo`; when `make contract` changes `schema.ts`, the hand-written answers keep the old shape and the tests stay green while the client's code fails against the real server.

## 4. Tests that find or check elements by CSS class

Decay issue: [#426](https://github.com/pvliesdonk/whatshisname/issues/426).

**Rule.** Skill, section 1, for a component test: it "checks its contract ... not its state variables or CSS classes", and finds elements "by role first (`getByRole`) and by test id last" ([component tests](../../design/reference/client-component-tests.md#where-svelte-puts-a-behaviour), Where Svelte puts a behaviour; Testing Library: what a test looks for). For a browser test: "Check what the page shows, not implementation details, and find elements by role" ([Playwright browser tests](../../design/reference/playwright-browser-tests.md#locators-assertions-and-waiting), What a browser test is for; Locators, assertions and waiting).

**Where, in component tests (7):**

- `client/src/lib/view/EntityList.svelte.test.ts:34`: `row.querySelector('.title')`
- `client/src/lib/view/EntityPanel.svelte.test.ts:56`: `document.querySelector('.summary')`
- `client/src/lib/view/EntityPanel.svelte.test.ts:75`: `mention.classList.contains('mention')`, for "in the accent"
- `client/src/routes/sample/[[entity]]/page.svelte.test.ts:85-87` and `:275-277`: `querySelector('.screen')` and `classList.contains('covered')`
- `client/src/routes/sample/[[entity]]/page.svelte.test.ts:114`: `querySelector('.screen')`
- `client/src/lib/view/SessionSheet.svelte.test.ts:73`: `querySelectorAll('dialog p')` has length 1, the markup's structure

**Where, in browser tests (7), each an element a role locator reaches:**

- `a[data-entity="…"]` for a list's row, a link with a name: `client/e2e/sample.spec.ts:645`, `:671`, `:695`, `:699`, `:724`, and `client/e2e/quality-floor.spec.ts:269`; `sample.spec.ts:355` finds the same row with `getByRole('link', { name: … })`
- `.entry p`: `client/e2e/sample.spec.ts:537`

Left out as needed: `.active-ripple` (`quality-floor.spec.ts:42`, waiting for m3-svelte's ripple), the visible panel's `section[tabindex="0"]:not([inert])`, `.row` and `locator('..')` where a test measures that element's layout, `label` over m3-svelte's radio, and the head's `meta` and `link`, which have no role.

**What it costs.** A class renamed or markup restructured fails these tests with no change a user sees; [unit test design](../../design/reference/unit-test-design-and-doubles.md#writing-unit-tests-swe-at-google-ch-11-12-vocke) calls such a test brittle. A class can also stay while what it stands for breaks: `.mention` passes whatever colour the accent is.

## 5. Stand-ins for what jsdom lacks, written in test files

Decay issue: [#427](https://github.com/pvliesdonk/whatshisname/issues/427).

**Rule.** `testing.md`, Test doubles: "In the client, what jsdom lacks is replaced by a stand-in in `client/tests/support/` (a dialog's `showModal`, the visual viewport)". Skill, section 7: "Put a fixture used by more than one test module ... in the client, in `client/tests/support/`." These are stubs, not fakes; the rule is where they live.

**Where.** `client/src/lib/view/MainScreen.svelte.test.ts:34-45` and `client/src/routes/sample/[[entity]]/page.svelte.test.ts:56-77` each set `Element.prototype.animate`, `Element.prototype.scrollTo` and a `matchMedia` in `beforeEach` and take them away in `afterEach`; nothing leaks. The copies already differ: the sample's `matchMedia` answers `(min-width: 840px)` and has `addEventListener`, the main screen's answers `false` to everything. `client/src/lib/view/still.test.ts:24-28`, a small test without jsdom, has a third `matchMedia` of its own. The sample's comment says jsdom "has no media queries"; jsdom 31.3.0 has `matchMedia` ([component tests](../../design/reference/client-component-tests.md#what-jsdom-shows-and-what-only-a-browser-shows)).

**What it costs.** Every new test that renders the main screen, whose tabs animate and scroll, copies the three stubs, and each copy can drift from the others; the skill's table of shared doubles names only the dialog and the viewport, so the next author does not find these.

## 6. Browser tests of conditions a lower test already checks

Not filed: three tests and about 4.5 s of 612.7 s summed, and the line between a copy and the one test of a wiring path is a judgement per test. The skill's section 9 has a test brought to the rules when it is next changed.

**Rule.** Skill, section 1: "Before adding a test, search `tests/` and `client/` for one that already asserts the same condition at a lower level. If one exists, do not add a higher-level copy"; "Write a browser test (Playwright, `client/e2e/`) only for what jsdom cannot show" ([testing a SvelteKit single-page app](../../design/reference/sveltekit-static-testing.md#which-kind-of-test-shows-what); [test sizes and levels](../../design/reference/test-sizes-and-levels.md#the-level-at-which-to-test-a-behaviour-and-duplication-across-levels)).

**Where.**

- `client/e2e/page.spec.ts:136-154` ("a page whose login ends while it is open says so when shown again"): `client/src/routes/layout.svelte.test.ts:72-86` dispatches the same `visibilitychange`, answers `/api/me` with 401 through the real client, and finds the alert. The browser run adds the built page in a real engine, nothing on the skill's list.
- `client/e2e/sample.spec.ts:592-612` ("the panel's bar asks, and the answer settles the sheet's session line too"): `client/src/routes/sample/[[entity]]/page.svelte.test.ts:331-346` checks the placeholder after the answer and the sheet's session line; `client/src/lib/view/EntryBar.svelte.test.ts:67-84` checks the disabled send and the focus moving to the field.
- `client/e2e/safe-areas.spec.ts:44-51` reads a static attribute of `client/src/app.html`, `viewport-fit=cover`; a small Vitest test reading `app.html?raw`, as `client/tests/theme-color.test.ts` does for `theme-color`, would show it. No lower test checks it today.

**Doubtful.** `page.spec.ts:80-95`, `:97-109` and `:172-188` each repeat what jsdom tests check of the layout and of the front page apart, but go through both and the real client together, which no jsdom test renders; each may be its path's one wiring test. `sample.spec.ts:614-632` repeats `NewEntitySheet.svelte.test.ts:117-142`, but in a real modal dialog, where jsdom has only `standInForDialogs`.

**Cost.** About 0.85 s per run in `page.spec.ts` and `sample.spec.ts` and 0.58 s in `safe-areas.spec.ts` (file averages), in both engines.

## 7. Nothing checks the browser tests' size tag

Decay issue: [#108](https://github.com/pvliesdonk/whatshisname/issues/108), open; not filed again.

**Rule.** Skill, section 2: "A Playwright test is large and carries `{ tag: '@large' }`; nothing checks that tag yet (#108)."

**Where.** All 298 runs in the listing carry the tag. Vitest's `include` (`client/vite.config.ts:63`) leaves `e2e/` out, so `size-runner.ts` never sees it; `test:browser` runs `playwright test` without `--grep`; neither `client/playwright.config.ts` nor the lint configuration names the tag.

**What it costs.** A new browser test without the tag passes, and a selection by tag would miss it.

## 8. Conditions the server tests check at two levels

Not filed: the server suite runs in under 3 s, and the cost is a second failing test when a refusal changes. The skill's section 9 has these brought to the rules when next changed.

**Rule.** Skill, section 1: "Test each condition of a behaviour once, at the lowest level that can observe it", and an API or CLI test "checks only what exists at that layer"; `testing.md`, The level a behaviour is tested at ([testing FastAPI in-process](../../design/reference/fastapi-in-process-tests.md#at-which-level-a-rule-is-tested)).

**Where.**

- `tests/api/test_serve.py:134` (`test_the_command_does_not_start_with_two_logins`) repeats `tests/api/test_oidc_settings.py:122` through the command; how a settings error becomes `SystemExit` is already `test_serve.py:64`.
- In `tests/api/test_oidc_login.py`, through `create_app`: `:327` (the API refused with 401 and its JSON) repeats `tests/api/test_login.py:82` and its `navigation-to-the-api` case (`:141`); `:575` (logout without a login session refused with 401) is the same guard; `:592` (the description and its page open, 2 cases) repeats `test_login.py:98`; `:121` (the cookie's `SameSite`, `Path`, `Secure`, `HttpOnly`) repeats `tests/api/test_login_sessions.py:147`, apart from `Domain` being absent.
- Doubtful: `tests/api/test_client_files.py:171`, `:182` and `:191` assert each path's `Cache-Control` through the served build, beside `cache_control` (`:58`) and the middleware (`:83`, `:90`); they also check what the build serves, which only they show. The redirect to the login page is asserted in four files, each arguably its own wiring path.

## 9. Size marks that do not match what a test does

Not filed: each is a change of mark or a test split, made when the test is next changed (skill, section 9); none compounds.

**Rule.** Skill, section 2: a small test does not "touch the disk except through an in-memory stand-in"; a medium test is for "the repository's own files"; "A small test finishes in under 100 ms ... mark the slow cases `medium`". `testing.md`, Test sizes: "A test that reads the real clock is medium too."

**Where.**

- `tests/scripts/test_image_inputs.py:13` reads `.dockerignore` when the module is imported, outside the size guard, and 8 of its 16 small tests depend on that file's content: `:18`, `:49` (4 cases), `:61` (2 cases), and `:80`, which also passes the repository's root to `main`. Editing `.dockerignore` fails small tests.
- `tests/scripts/test_check_references.py:333` (`test_frontmatter_nested_too_deep_is_one_finding`, `"[" * 2000`), small, took 0.55 s, the slowest test of the suite and about a fifth of its run.
- `tests/api/test_login_sessions.py:141` (`test_the_store_reads_the_monotonic_clock_by_default`), small, reads the real clock. The `monotonic` case at `:215` does too, but `testing.md` names it as the fake clock's shared test.
- Doubtful: 34 small Vitest tests import a repository file with `?raw`: `client/tests/favicon.test.ts` (2), `client/tests/theme-color.test.ts` (1), `client/tests/scripts/generate-theme.test.ts` (1 of 3) and `client/src/lib/theme/contrast.test.ts` (30 of 31). Vite reads the file when the module is imported, as it reads code; `client/tests/separation.test.ts` and `client/tests/boundary/`, which read files in the test, are medium.

## 10. Parametrized cases that repeat a branch

Not filed: no measurable time, and each fix is local to one test.

**Rule.** Skill, section 5: "Drop a case that repeats another case's branch"; "Parametrize independent axes separately. Stack `parametrize` decorators only for axes that interact, and say how they interact in a comment" ([pytest test design](../../design/reference/pytest-test-design.md), Parametrize and subtests: stacked decorators produce "all combinations").

**Where.**

- Three stacked pairs whose own comments call the axes independent, 32 cases where separate parametrizing would give 21: `tests/api/test_oidc_settings.py:77-86` (2 × 5, "The two axes are independent"), `:104-119` (2 × 5, the same words) and `tests/scripts/test_check_references.py:85-90` (4 × 3). In the first, `"-1"`, `"1.5"` and `"a week"` all fail `not text.isdecimal()` in `_hours` (`src/whatshisname/api/oidc.py:158`).
- `tests/api/test_login.py:98` parametrizes over `sorted(OPEN_PATHS)`, 5 cases of one branch taken from the unit's own constant, so a path removed from it cannot fail the test; `:104` and `:111` repeat two of those cases by name.
- One branch each: `tests/api/test_forgery.py:52` (3 methods), `:58` (5; `PROPFIND` is arguably a class of its own) and `:76` (3 sites); `tests/scripts/test_check_boundary.py:89` (14 modules) and `:130` (4 built-ins), whose aim of pinning the names `:96` already meets; `tests/scripts/test_check_pr_title.py:30` (3 types).

## 11. Browser tests that read once instead of waiting

Not filed: no run has been seen to flake (run 1: none flaky, with `retries: 0`).

**Rule.** Skill, section 4: "wait through locators and web-first assertions" ([Playwright browser tests](../../design/reference/playwright-browser-tests.md#locators-assertions-and-waiting): `expect(await locator.isVisible())` "checks once and does not wait").

**Where.** `client/e2e/safe-areas.spec.ts:63-70` reads the title's, the menu's and the bar's boxes once, right after the safe-area insets change and the menu opens; `:91-96` reads boxes once after the viewport and the insets change. The same file polls after the same change at `:85-87`.

## 12. A component test that reads back what it wrote

Not filed: one test.

**Rule.** Skill, section 8: meet the floors "with tests that would fail if the behaviour broke, never with tests that only execute lines".

**Where.** `client/src/lib/view/NewEntitySheet.svelte.test.ts:59-66` ("takes another list when one is chosen") sets the select's `value` with `fireEvent.change(list, { target: { value: 'quests' } })` and asserts that `value` is `'quests'`. The component binds it (`bind:value={chosen}`), but nothing else it shows or calls reads `chosen` yet, so the assertion reads back what the event wrote. In a scratch copy of the client with `bind:value={chosen}` changed to `value={chosen}` at `client/src/lib/view/NewEntitySheet.svelte:63`, the test still passed, with the file's other nine tests [observed: `npx vitest run src/lib/view/NewEntitySheet.svelte.test.ts --reporter=verbose`, 22 December 2026; the copy deleted afterwards].

## Observed, but no rule covers it

These are not violations of the skill or `testing.md`; they are listed so the owner can decide whether a rule should cover them.

- **Tests read the environment they are started in.** With `WHATSHISNAME_CLIENT_DIR` set, 14 server tests fail (`test_app.py`, `test_forgery.py`, `test_login.py`, `test_oidc_login.py`, `test_serve.py`, `test_export_openapi.py`); with `WHATSHISNAME_OIDC_ISSUER` set, 14 in `test_serve.py` fail. They build the application or run the command without removing the variable, as the `client` fixture does. [Test sizes and levels](../../design/reference/test-sizes-and-levels.md#hermeticity), Hermeticity, asks a test to "assume as little as possible about the outside environment"; the skill's section 7 covers setting the environment, not reading it.
- **Loops and conditionals inside tests**, in both suites (for example `tests/api/test_login.py:158`, `tests/test_agent_instructions.py:113-140`, `client/src/lib/api/client.test.ts:128`, `client/e2e/install.spec.ts:35`). Only [unit test design](../../design/reference/unit-test-design-and-doubles.md#writing-unit-tests-swe-at-google-ch-11-12-vocke) discourages them, quoting Google.
- **jsdom component tests are medium where some would pass as small.** The skill makes a component test in jsdom medium (section 2, after the foundation design, section 7), so this follows the rule; [component tests](../../design/reference/client-component-tests.md#what-size-a-jsdom-component-test-is) records that one that only renders passed the guard tagged small.
- **Testing Library's `findBy` queries and `vi.waitFor` poll on real timers** in medium jsdom tests: 18 `findBy` and 2 `vi.waitFor` in `client/src/routes/page.svelte.test.ts`, one `findBy` in `layout.svelte.test.ts`. Whether that is "waiting on a real timer" (section 4) is unclear: they resolve on a DOM change, and each test took under 50 ms.
- **Units that reach I/O without a seam**, so their tests patch it in, as section 3 allows when no seam exists: `client/src/routes/+layout.svelte:28` and `+page.svelte:25` call `createApi` without a `fetch`, so 7 tests stub the global `fetch`; the sample's page imports `sampleCampaign` directly, so its test `vi.mock`s `#lib/sample/campaign.ts` (`client/src/routes/sample/[[entity]]/page.svelte.test.ts:35`).
- **Logic tested only through a component**, which section 1 puts as a question, not a rule: the front page's mapping of logout answers to messages (`+page.svelte`), and the layout's choice to go back to the kept place.
- **Helpers shared between test modules from a test module**: `tests/scripts/test_check_reference_markers.py:12` imports from `test_check_references.py`; `client/e2e/` copies `openMenu` (two versions), `PREFIXED_PAGE` and `CHROMIUM_ONLY` between specs. Section 7's sentence is about fixtures.
