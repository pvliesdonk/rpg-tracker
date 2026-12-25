---
type: Reference
title: "Copying text from a web page on a phone"
description: When navigator.clipboard.writeText works and how it refuses in Chromium and WebKit, what a headless test browser allows, and how one tap selects a whole text.
subject_version: "Clipboard API and events, editor's draft read 2026-12-24; CSS Basic User Interface Module Level 4, editor's draft read 2026-12-24; Chromium headless 161.0.8219.4 and WebKit with Playwright 1.66.1"
valid_for: "The asynchronous Clipboard API as Chromium and WebKit have it; read again when a browser changes who may write to the clipboard"
generated:
  by: process:researching-references
  at: 2026-12-24T22:38:00+00:00
stale_after: 2027-06-24T00:00:00+00:00
status: stable
sources:
  - id: clipboard-spec
    title: "Clipboard API and events, W3C editor's draft: 7.1 Navigator Interface, 7.3.4 writeText(data), 9.2.1 check clipboard write permission"
    resource: https://w3c.github.io/clipboard-apis/
    accessed: 2026-12-24
  - id: webkit-clipboard
    title: "WebKit blog, Async Clipboard API"
    resource: https://webkit.org/blog/10855/async-clipboard-api/
    accessed: 2026-12-24
  - id: mdn-clipboard
    title: "MDN, Clipboard API: Security considerations"
    resource: https://developer.mozilla.org/en-US/docs/Web/API/Clipboard_API
    accessed: 2026-12-24
  - id: css-ui
    title: "CSS Basic User Interface Module Level 4, editor's draft: user-select"
    resource: https://drafts.csswg.org/css-ui-4/#content-selection
    accessed: 2026-12-24
---

# Copying text from a web page on a phone

## Scope

- Covers: writing plain text to the clipboard from a button, the ways that fails, what the browser tests' engines allow, and selecting a whole text with one tap.
- Does not cover: reading the clipboard, copying anything but text, the older `document.execCommand('copy')`.
- Depended on by: the line for a user without a member, `client/src/lib/view/NotInRoster.svelte` ([The look](../look.md), Not in the roster), and the browser tests' `client/e2e/clipboard.ts`.

## Claims

### Writing text

- `navigator.clipboard` exists in a secure context only; its interface and the attribute are both marked `[SecureContext]`. [source: clipboard-spec] (7.1) WebKit says the same: it "is not present for http:// websites". [source: webkit-clipboard] On a page at an `http://` address with a name of its own, Chromium had no `navigator.clipboard`; at `http://127.0.0.1` it had one. [observed: a page of one button, headless Chromium 161, 2026-12-24]
- So calling it there throws a `TypeError` before there is any promise, which a `try` around an awaited call catches as well as a refusal. Held by `client/src/lib/view/NotInRoster.svelte.test.ts`, "says that copying did not work when there is no clipboard, as without https".
- `writeText()` gives a promise, which is rejected with a `NotAllowedError` when the browser does not allow the write. [source: clipboard-spec] (7.3.4)
- WebKit allows a write only during a user's gesture, such as in a `click` handler, and rejects at once outside one. [source: webkit-clipboard] The draft asks for transient activation, or for a permission. [source: clipboard-spec] (9.2.1) So the call is the handler's first, with no other wait before it.
- The permission `clipboard-write` is Chromium's: Firefox and Safari do not have it and do not plan to. [source: mdn-clipboard]

### In the browser tests

- Headless Chromium rejected a write from a real click with `NotAllowedError`, "Write permission denied.", the permission being `prompt`, and took it once the context was granted `clipboard-write`. [observed: the same page, with and without Playwright's `grantPermissions`, 2026-12-24]
- Playwright's WebKit took it from a click with nothing granted. [observed: `client/e2e/page.spec.ts`, "one tap selects the whole identifier, and Copy copies it", 2026-12-24]
- Chrome on a phone copies from a tap without asking. [unverified] A tap on Copy on the owner's phone would show it; the page says so when it is refused, and the text can still be selected.

### Selecting all of a text

- With `user-select: all`, a selection that would contain part of an element contains all of it. [source: css-ui] One click on such a text selected the whole of it in Chromium and in WebKit, with `-webkit-user-select: all` written beside it. [observed: the same test] A finger's long press on a real phone was not tried.

## Where this project departs from the subject

Nowhere.

## Not covered

What a phone shows by itself after a copy (Android's own notice), and whether a clipboard shared between a user's devices passes the text on.
