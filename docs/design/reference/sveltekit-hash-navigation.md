---
type: Reference
title: "Moving between a screen and an entity's panel in SvelteKit's hash router"
description: What SvelteKit 3.5's hash router does when one page serves two addresses through an optional parameter, how goto replaces a history entry, what afterNavigate reports on the first load, how shallow routing compares, and what an address changed from script does.
subject_version: "SvelteKit 3.5.3 (types/index.d.ts and the docs it links, read in client/node_modules and through the Svelte MCP server); Chromium headless shell 161 with Playwright 1.66.1"
valid_for: "SvelteKit 3.x with router.type 'hash'"
generated:
  by: process:researching-references
  at: 2026-12-21T11:10:00+00:00
stale_after: 2027-06-21T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-21T11:12:00+00:00
status: stable
sources:
  - id: kit-advanced-routing
    title: "SvelteKit docs, Advanced routing: Optional parameters"
    resource: https://svelte.dev/docs/kit/advanced-routing#Optional-parameters
    accessed: 2026-12-21
  - id: kit-shallow
    title: "SvelteKit docs, Page state & shallow routing"
    resource: https://svelte.dev/docs/kit/shallow-routing
    accessed: 2026-12-21
  - id: kit-types
    title: "SvelteKit 3.5.3, types/index.d.ts: GotoOptions and NavigationType (read in client/node_modules)"
    resource: https://github.com/sveltejs/kit/blob/main/packages/kit/types/index.d.ts
    accessed: 2026-12-21
---

# Moving between a screen and an entity's panel in SvelteKit's hash router

## Scope

The sample's main screen and an entity's panel are one page at two addresses, `#/sample` and `#/sample/<id>` (`client/src/routes/sample/[[entity]]/+page.svelte`; [The look](../look.md), The panel). This page records what SvelteKit's hash router does with that, as far as the panel depends on it: whether the main screen stays as it was, what a reload and the phone's back gesture do, how Back replaces the panel's place in the history, and what was weighed and not used. How the build serves a hash-routed client is [its own page](sveltekit-spa-served-by-python.md).

## Claims

### One page at two addresses

- A parameter in double brackets is optional: `[[lang]]/home` matches both `home` and `en/home`, and both are one page. [source: kit-advanced-routing] (Optional parameters)
- Under the hash router, a link from `#/probe` to `#/probe/a`, then to `#/probe/b`, and the browser's back twice, kept one instance of the page mounted (`onMount` ran once) and kept its state, while `page.params` followed the address each time. A reload at `#/probe/b` rendered the page with that parameter. [observed: a throwaway route `src/routes/probe/[[x]]/+page.svelte` and a Playwright spec, Chromium at Pixel 7 size, 2026-12-21]
- `afterNavigate` reported `enter` with no `from` for the first load, at `#/probe/a` as at `#/probe`; `link` for a link clicked inside the app; `popstate` for the browser's back. [source: kit-types] (`NavigationType`: `enter` "The app has hydrated/started") [observed: the same probe]
- Setting `location.hash` from script, from `#/sample` to `#/sample/brackwater`, loaded the document again: a value set on `window` before was gone after, and the main screen was back on its first list. A link inside the app does not. [observed: a Playwright spec on the sample, Chromium, 2026-12-21] So a test reaches the panel by a link or by loading its address, not by assigning the hash.

### Replacing the history entry

- `goto`'s `replace: true` replaces the current history entry instead of adding one; `replaceState` is its deprecated name. Its `reset`, true by default except for a shallow navigation, puts the scroll position back to the top and focus on `<body>` once the navigation completes. [source: kit-types] (`GotoOptions`)
- Back on a panel opened at its own address left `history.length` as it was and showed `#/sample`. [observed: `client/e2e/sample.spec.ts`] Held by `client/e2e/sample.spec.ts`, "Back on a panel opened at its address shows the main screen, in the panel's place in the history".

### Shallow routing, weighed

- `goto(url, { shallow: true, state })` adds a history entry and sets `page.state` without navigating, so a modal closes on the back gesture; the docs recommend it for a modal a user may swipe back from. Without `persistState`, `page.state` is not restored after a reload, and a reload lands on the URL given to `goto`, not on the page shown. [source: kit-shallow]

## Where this project departs from the subject

- The panel is at an address of its own, `#/sample/<id>`, not in `page.state` with shallow routing. A reload and the return from logging in again keep only the address (the layout keeps `location.hash`), so an entity's identity must be in it; the optional parameter keeps the main screen mounted under the panel, which shallow routing was the other way to get. Held by `client/e2e/sample.spec.ts`, "an entity's address shows its panel over the main screen, and a reload keeps it".
- The panel's Back replaces the panel's entry with `#/sample` (`replace: true`), so Back on a panel the app opened on does not leave the app, as `history.back()` would. When a row in the app opens the panel (#339's next pull request), Back will need to go back in the history instead.

## Not covered

Safari's engine (#336); the back gesture on a phone, which a test stands in for with Playwright's `goBack`; scroll positions of the main screen's lists across a panel, which the next pull request checks once rows are links.
