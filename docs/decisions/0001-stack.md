# 0001. A FastAPI server and a SvelteKit single-page client, in one image

- Status: Accepted
- Date: 13 December 2026
- Decided by: the owner, Peter van Liesdonk, in approving the foundation design (`docs/superpowers/specs/2026-12-13-repo-foundation-design.md`, sections 4 and 5)

## Context

The notebook is used at the table on phones, by about six people, and is self-hosted by the owner. The product spec puts its hardest parts in the browser: the `@` popup above a phone keyboard, lists that must not move under a finger, and text kept on the device while it is unsent.

What the owner said, as recorded in the foundation design:

- "We want to do this properly using best practices. Never quick or MVP, but properly architected and maintainable. Using proper CI and tests." (section 1)
- "The owner's reasons: his Python is stronger than his TypeScript, and he wants data model, API and interface loosely coupled." (section 4, approach A; the design's report of what he said)

## Options considered

The design's section 4 and the product spec's section 14 weigh these:

- **A. FastAPI server, SvelteKit client in single-page mode, one image.** The server describes its API in a generated OpenAPI document; the client is built to static files that the server serves.
- **B. Server-rendered Python with htmx.** Leans hardest on Python. Rejected in the design: the hard parts are in the browser, and this approach turns the JSON API into HTML fragments, which gives up the separation between data, API and interface.
- **C. Full-stack TypeScript (SvelteKit with SQLite).** One language and shared types. Rejected in the product spec: there is no generated contract between data and interface, and all of it would be in the owner's weaker language.
- **PocketBase as the backend** (product spec, section 14). Rejected there: its login uses its own accounts, so trusting the proxy's username needs custom middleware, the domain rules would become hooks around a generic record API, and the project would follow PocketBase's upgrade path.

Within A, SvelteKit rather than plain Svelte with Vite, because Svelte's documentation recommends SvelteKit for new projects and plain Svelte usually needs a router added (design, section 4).

## Decision

Approach A. From the design's section 5, the owner's decisions: "The stack in 4A, with SvelteKit."

- The server is Python with FastAPI. Everything it answers is JSON under `/api`, described by the OpenAPI document FastAPI generates.
- The client is SvelteKit in single-page mode (`ssr = false`, the static adapter with a fallback page), in strict TypeScript.
- A typed client generated from the OpenAPI document is committed, and the client's code calls the server only through it (#18).
- One image serves the API and the client's static files (#20).

## Consequences

- Two toolchains, each held to the same gates: lint, types, sized tests and the same coverage floors on both sides. The design names the client being treated as second-class as an anti-goal, so neither side's floor is lower.
- The OpenAPI document is the contract. An API change shows up in review as a diff of the generated client, and CI fails when the committed client does not match the server (#18).
- Because the client is static files, it can be wrapped in a native shell later without a rewrite; the design's section 12 lists the three constraints that keep that possible, and they cost nothing now.
- The client does all rendering, so its domain rules live in a module free of Svelte and browser APIs (`client/src/lib/domain/`), matching the server's `rpg_tracker.domain`.
- The product spec's section 12 named Svelte with Vite; the foundation design superseded that line, as the spec's header says, and this record carries the decision.
