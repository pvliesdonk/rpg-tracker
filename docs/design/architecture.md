# Architecture

This page describes the system as it is built on `main`: the thin slice of the foundation milestone. It says what exists, not what is planned; a planned piece appears only as a gap, with the issue that fills it. When the code and this page disagree, one of them is fixed in the same pull request.

The reasons behind the shape are in the decision records: [the stack](../decisions/0001-stack.md), [the repository layout](../decisions/0002-repository-layout.md) and [one server process](../decisions/0003-single-server-process.md). What can go wrong, and what a user can expect, is in the [threat model](threat-model.md).

## Overview

Two programs, built and tested separately, that do not yet talk to each other:

- the **server**, a Python package (`rpg_tracker`) that answers HTTP under `/api`;
- the **client**, a SvelteKit application in `client/`, built to static files and rendered entirely in the browser.

The server can also serve the client's build, so that a browser loads the page and calls the API from one origin (Server, below). One image ships both that way (Image, below). The generated API client that will join the two does not exist yet ([#18](https://github.com/pvliesdonk/rpg-tracker/issues/18)). Today the page shows a fixed example and makes no request.

```
browser ── page and scripts ──> client build (vite dev server, or the server with RPG_TRACKER_CLIENT_DIR set)
browser ── JSON under /api ───> server (uvicorn, FastAPI)   [no call yet, #18]
```

The slice holds no data, has no database and no login. Nothing a user writes is stored anywhere.

## Server

`src/rpg_tracker/` has two packages, split by what they may import.

| Package | Holds | May import |
|---|---|---|
| `rpg_tracker.api` | The HTTP layer: the application factory (`app.py`), the shapes of what the API sends and receives (`schemas.py`, Pydantic models), and the cache headers of the client's build (`client_files.py`) | FastAPI, Pydantic, the domain package |
| `rpg_tracker.domain` | Domain rules. Today one: `text.fold`, the form of a name used to match and sort it (case-folded, accents removed, compatibility characters expanded) | The standard library and other domain modules |

The import rule for `domain` is written in the package's docstring and checked by `make boundary-server` (`scripts/check_boundary.py`).

`rpg_tracker.api.app.create_app()` builds a new FastAPI application each time it is called; nothing is created at import. It is run with `uvicorn rpg_tracker.api.app:create_app --factory`. The application answers three paths, all under `/api`, so that every path outside it is left to the client:

| Path | Answers |
|---|---|
| `GET /api/version` | `{"name": "rpg-tracker", "version": "<package version>"}`, the version read from the installed package's metadata |
| `GET /api/openapi.json` | The OpenAPI description FastAPI generates from the routes and schemas |
| `GET /api/docs` | FastAPI's interactive page for the description, which loads its scripts and styles from outside hosts ([#42](https://github.com/pvliesdonk/rpg-tracker/issues/42)) |

Two settings of the factory shape what a client will see:

- Trailing slashes are not redirected (`redirect_slashes=False`). A path that differs only by its trailing slash is unknown and answers 404. The reason is in the code: under `/api`, a redirect is how an expired login will look to the client, so the server itself never sends one there.
- The OAuth2 redirect helper page FastAPI would add at `/docs/oauth2-redirect` is switched off, because it would sit outside `/api` and nothing signs in through the interactive page.

When the environment variable `RPG_TRACKER_CLIENT_DIR` names the client's build (`client/build`), the factory serves it with FastAPI's `app.frontend()`, whose routes come after every path operation:

- a file the build holds is served as it is;
- any other GET or HEAD whose `Accept` names HTML gets the fallback page, `index.html`, with status 200, so the client's router takes over a deep link;
- anything else is a 404, so a script or stylesheet missing after an update is never answered with the page, and the API client's request for an unknown `/api` path still gets the JSON 404;
- a wrong method on an API route still gets the router's 405.

A browser navigation to an unknown `/api` path gets the page too; only an address typed into a browser does that. The middleware `ClientCacheControl` (`client_files.py`) adds `Cache-Control` to each 200 or 304 outside `/api`, chosen from the answer: `public, max-age=31536000, immutable` for a file under `_app/immutable/`, whose names change with their content, unless the answer is HTML (the page, answered to a navigation under a chunk's name), and `no-cache` for everything else, the fallback page and every 304 included, so a phone revalidates it and sees a new build on its next visit. Every answer outside `/api` also carries `Vary: Accept`, since `Accept` decides between a file, the page and a 404.

A missing build directory, or one without `index.html`, stops the server from starting (`check_dir=True`). Unset, the server answers only `/api`, as the tests and `make serve-api` run it. The sources for each rule, and why the fallback is named `index.html` against SvelteKit's advice, are in the reference [A SvelteKit single-page build served by a Python server](reference/sveltekit-spa-served-by-python.md).

The server keeps no state between requests, and does no I/O beyond answering HTTP and reading the client's build.

## Client

`client/` is a SvelteKit project with `@sveltejs/adapter-static`. It is a single-page application:

- `src/routes/+layout.ts` sets `ssr = false`, so every page is rendered in the browser.
- The build (`npm run build`, output in `client/build/`) is static files plus a fallback page, `index.html`, which a server answers to a browser's navigation to any path the build does not know, so the client's router can take over (the server does this when it serves the build; see Server). `make build-client` fails if the fallback page is missing. The name `index.html` is what FastAPI's `app.frontend()` takes; SvelteKit advises against it only for a build with a prerendered home page, and this one prerenders nothing.

What it holds:

| Place | Holds |
|---|---|
| `src/routes/` | One layout (sets the document title) and one page, which shows the totals of a fixed example purse |
| `src/lib/domain/` | Domain rules free of Svelte, SvelteKit and browser-only APIs. Today one: `purse.ts`, `purseTotals`, which adds up a list of signed coin changes per denomination and refuses amounts and totals that are not exact whole numbers |
| `messages/en.json` | Every text a user reads, compiled by Paraglide into `src/lib/paraglide/` (generated, not committed); components call `m.some_message()`. Only English ships, and the locale is never read from the address or a cookie |

Modules under `src/lib/` are imported as `#lib/...` (a Node subpath import in `package.json`), with the file extension. The import rule for `src/lib/domain/` is checked by `make lint-client` (the domain block of `client/eslint.config.js`) and `make boundary-client` (`client/tsconfig.domain.json`).

## Contract between server and client

Not built. The plan ([#18](https://github.com/pvliesdonk/rpg-tracker/issues/18)) is that the server's OpenAPI description generates a typed client, committed to the repository, which is the only way the client calls the server; CI regenerates it and fails on a difference. Until then the description at `/api/openapi.json` exists but nothing reads it.

## Build and gates

Both sides are built and checked from the repository root with `make` (`make help` lists the targets; `make check` runs them all). In short:

| | Server | Client |
|---|---|---|
| Toolchain | Python 3.14, `uv` with `uv.lock` | Node.js 26, npm with `package-lock.json` |
| Lint and format | Ruff, every rule set, complexity limits from the first line | ESLint, Prettier |
| Types | mypy, strict | `svelte-check`, TypeScript strict |
| Tests | pytest with size marks and the size guard | Vitest with size tags, the small-test guard and the warnings check; component tests in jsdom |
| Coverage floors | 90 % statements, 80 % branches, 90 % of changed lines | the same |
| References | `make references` checks the reference pages in `docs/design/reference/` | |
| Licences | `make licences` (`reuse lint`, REUSE Specification 3.3) checks that every tracked file states its copyright and licence, in a header or through `REUSE.toml` | the same job |
| SonarQube | SonarQube Cloud analyses both sides with their coverage reports, in CI only; the job fails when the quality gate does | the same job |

CI (`.github/workflows/ci.yml`) runs one job per gate and side on every pull request and on `main`, plus `references`, `licences` and `sonar`, which cover both sides; the job `CI Success` passes only when all of them did.

## Image

`Dockerfile` builds one image in three stages: the client's build (Node from `client/.node-version`, `npm ci`, `npm run build`), the server installed with its locked dependencies into a virtual environment as a wheel (Python from `.python-version`, uv inside `pyproject.toml`'s `required-version`), and a runtime stage that holds only that environment and the client's build. Every base image is pinned by digest, and Renovate's `dockerfile` manager moves tag and digest in a group of its own that waits for a person, who runs `make image-check` before merging it.

The runtime stage sets `RPG_TRACKER_CLIENT_DIR=/app/client` and starts exactly one uvicorn process on port 8000, as decision [0003](../decisions/0003-single-server-process.md) requires, as an unprivileged user (uid 10001). Its health check asks for `/api/version` from inside the container. `.dockerignore` lets in only what the stages copy.

`compose.yaml` is the example to run it from. It publishes no port, so only a reverse proxy on the same network reaches it (threat model, T10), and it runs the container read-only, with every capability dropped and no new privileges. `make image` builds the image; `make image-check` starts the compose example, waits for the health check, asks for `/api/version` and for `/` as a browser navigation from inside the container, and stops it. No CI job builds the image, and it is never published: how the image is built, checked and delivered is decided with the "Running at home" milestone ([#2](https://github.com/pvliesdonk/rpg-tracker/issues/2)), and the evidence is in the reference [Building, checking and publishing the server's container image](reference/container-image-ci.md).

## Not built yet

Each of these is a foundation issue: the API contract (#18), the boundary checker (#19), the browser test at phone width (#21), tests generated from the API description (#22). The product's own parts (storage, login, live updates, pictures) belong to later milestones in [the roadmap](roadmap.md).
