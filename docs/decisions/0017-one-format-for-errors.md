# 0017. Every error of the API is an RFC 9457 problem, and each client writes the text a user reads

- Status: Accepted
- Date: 23 December 2026
- Decided by: the owner, in the conversation that researched issue [#391](https://github.com/pvliesdonk/whatshisname/issues/391): answering Q4 ("yes") and Q5 ("agreed") on 22 December 2026 ([round 1](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7968419999)); then approving the design on 23 December 2026, after [#437](https://github.com/pvliesdonk/whatshisname/pull/437) merged ("Yes", [comment](https://github.com/pvliesdonk/whatshisname/issues/391#issuecomment-7986497948)); recorded by the agent

## Context

FastAPI answers errors in three formats, and its default answer to an invalid request repeats what was sent, a password field included. The notebook's own refusals use the first of them, and are told apart only by their status and their English text.

The evidence is in one reference, read on 22 December 2026: [errors of an HTTP API](../design/reference/http-api-errors.md). The [API design](../superpowers/specs/2026-12-23-api-design.md), section 5, holds the details.

## Options considered

The summaries below are the record writer's, from the design page, the round comments on #391 and the references.

- **The format** (Q4).
  - *RFC 9457 problem details.* The published standard, with a `type` that says which error it is and room for members of our own. FastAPI has no support for it, so the notebook replaces its handlers.
  - *FastAPI's `detail`.* Nothing to build, but its shape varies and it repeats the input.
- **Who writes the user's text** (Q5).
  - *Each client, from the type.* It fits the screen and its language.
  - *The server.* One text for all, which would tie every interface to the page's words.

## Decision

- **Every error under `/api` is `application/problem+json`**, the existing refusals and unknown addresses included. Outside `/api` the refusals stay plain, since they are for a browser opening a page.
- **`type` is a fixed address** that does not change once released. A client decides by it and writes what a user reads. `title` and `detail` are for whoever builds a client.
- **An error never repeats what was sent.**

## Consequences

The reasoning below is the record writer's.

- **The existing refusals change shape** when this is built, with [`login.md`](../design/login.md) and the page's API client in the same pull request.
- **A new kind of error adds a type to the documentation.**
- **A test compares every route's errors with the description.**
- **Revisit** when FastAPI supports problem details itself: its roadmap lists them.
