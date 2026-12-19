# Plan: a page whose login has ended says so (#282)

Two stacked pull requests, bottom first. The decisions are on [#282](https://github.com/pvliesdonk/rpg-tracker/issues/282) ("Settled on 19 December 2026" and the owner's follow-up comment); what is built is described in `docs/design/login.md`, "Telling the client".

## PR 1 — `feat(client): say when the login has ended` (done)

Branch `feat/ended-login`, base `main`. `Refs #282`.

- [x] The API client turns every 401 into the failure `login-ended` and calls `onLoginEnded` (an openapi-fetch `onResponse` middleware).
- [x] `client/src/lib/login.svelte.ts`: the ended state, and asking again when the page is shown again.
- [x] The layout's alert with "Log in again" as a full page load; the page leaves an ended login to it.
- [x] Unit and browser tests; `login.md`, `architecture.md`, the roadmap's settled list, the two references.
- [x] Gates, `self-reviewing` against `main`, push, draft PR.

## PR 2 — `feat(client): bring a person back to where they were after logging in again` (done)

Branch `feat/ended-login-return`, base `feat/ended-login`. `Closes #282`.

- [x] Before the link leaves, the page keeps its `#/...` address in the tab's session storage; after the login it goes back to it once, only if it starts with `#/`, and forgets it.
- [x] Tests; `login.md`; the threat model's line for what the tab keeps.
- [x] Gates, `self-reviewing` against `feat/ended-login`, push, draft PR.
