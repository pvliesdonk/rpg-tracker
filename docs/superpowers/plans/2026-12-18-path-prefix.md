# The image under a path prefix (#262) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One published image serves the notebook at a domain's root or under any path prefix, with no rebuild and no setting.

**Architecture:** The client switches to SvelteKit's hash router, which computes its base in the browser; a post-build step makes the fallback page's asset links relative; the API address becomes relative to the page. The server is unchanged; the proxy strips the prefix.

**Tech Stack:** SvelteKit 3.5.3 with adapter-static, Vite, Vitest, Playwright, Node 26 (runs `.ts` directly).

**Spec:** `docs/superpowers/specs/2026-12-18-path-prefix-design.md`

## Global Constraints

- SPDX header lines on every new source file; Google-style docstrings are for Python, JSDoc comments on exported TypeScript functions.
- Every test carries one size tag (`small`, `medium`, `large`).
- Prefix used in tests and docs: `/tracker`.
- `make format`, then `make check`, pass before the push; `self-reviewing` recorded.

## Review Focus

- The page loaded at `/tracker` without the trailing slash: assets resolve at the root and fail; the docs must tell the operator to redirect.
- A deep path under the prefix (`/tracker/a/b`) answered with the fallback page: relative links resolve one level too deep.
- A SvelteKit upgrade that stops writing `/_app/` into the fallback page, or writes it in a new form: the build step must fail, not pass silently.
- `VITE_API_BASE_URL` set at build time (a native shell): still used as given.
- The client's own tests that assumed `apiBaseUrl()` is empty.

---

### Task 1: Relative links in the fallback page

**Files:**
- Create: `client/scripts/relative-fallback.ts`
- Create: `client/tests/scripts/relative-fallback.test.ts`
- Modify: `client/package.json` (`build`), `client/tsconfig.json` (include `scripts`), `client/vite.config.ts` (coverage include `scripts/**/*.ts`)

**Interfaces:**
- Produces: `relativeAssetLinks(html: string): string` — every `"/_app/` and `('/_app/`-style quoted absolute link to `/_app/` becomes `./_app/`; throws `Error` when the page holds none.

- [ ] Step 1: tests (small): a page with `href="/_app/immutable/x.js"` and `import("/_app/immutable/y.js")` comes back with `./_app/` in both and nothing else changed; a page with no `/_app/` link throws; `/_app/` not at the start of a quoted value (`"/x/_app/"`) is left alone.
- [ ] Step 2: run `cd client && npx vitest run tests/scripts/relative-fallback.test.ts` — Expected: FAIL, module missing.
- [ ] Step 3: implement the function and a main that rewrites the file named by its argument in place.
- [ ] Step 4: run the test — Expected: PASS.
- [ ] Step 5: `build` becomes `vite build && node scripts/relative-fallback.ts build/index.html`; commit.

### Task 2: Hash routing and a relative API address

**Files:**
- Modify: `client/vite.config.ts` (`router: { type: 'hash' }`, comment), `client/src/lib/config.ts`, `client/src/lib/config.test.ts`
- Delete: `client/src/routes/+layout.ts`, `client/src/routes/layout.test.ts`

**Interfaces:**
- Produces: `apiBaseUrl(): string` returns `'.'` when `VITE_API_BASE_URL` is unset, the set value otherwise.

- [ ] Step 1: change the config test's unset case to expect `'.'`; run — Expected: FAIL.
- [ ] Step 2: implement; run — Expected: PASS.
- [ ] Step 3: set hash routing, delete the layout file and its test; `cd client && npm run build` — Expected: success, `build/index.html` links `./_app/` only and its base reads `new URL('.', location)`.
- [ ] Step 4: `make test` client side green; commit.

### Task 3: The page under a prefix, in a browser

**Files:**
- Create: `client/e2e/prefix-proxy.ts` — a Node `http` server on port 4791 that answers `/tracker` with a 301 to `/tracker/`, strips `/tracker` from `/tracker/...` and forwards to the preview at 4790, and answers 404 elsewhere.
- Modify: `client/playwright.config.ts` (third web server), `client/e2e/page.spec.ts` (a second test)

- [ ] Step 1: the test (large): `page.goto('http://127.0.0.1:4791/tracker/')` shows the server's version in the status, and no request leaves `/tracker/`; and `/tracker` lands on `/tracker/`.
- [ ] Step 2: run before the proxy exists — Expected: FAIL (connection refused).
- [ ] Step 3: implement the proxy and register it; run `make test-browser` (or `cd client && npm run test:browser`) — Expected: both tests PASS.
- [ ] Step 4: commit.

### Task 4: Docs

- `docs/design/architecture.md`: client section (hash routing, relative links, `./api`), Image section (running under a prefix, trailing-slash redirect).
- `docs/design/reference/sveltekit-spa-served-by-python.md` + `log.md`: hash routing claims (runtime base expression, `router_hash_page_options`, fallback still absolute) with `[observed]` on 3.5.3 and pins.
- `README.md`: running under a prefix, Traefik labels sketch (strip prefix, redirect to the trailing slash).
- Commit; `make format`, `make check`; self-review; push; draft PR `feat(client): serve the page under any path prefix` closing #262.
