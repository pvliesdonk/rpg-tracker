# Architecture

This page describes the system as it is built on `main`: the thin slice of the foundation milestone. It says what exists, not what is planned; a planned piece appears only as a gap, with the issue that fills it. When the code and this page disagree, one of them is fixed in the same pull request. Each part of the product gets a page of its own in `docs/design/`, linked from the overview below, with the pull request that builds its first feature; the product spec (`../superpowers/specs/2026-12-12-party-notebook-design.md`) stays the plan for the rest.

The reasons behind the shape are in the decision records: [the stack](../decisions/0001-stack.md), [the repository layout](../decisions/0002-repository-layout.md) and [one server process](../decisions/0003-single-server-process.md). What can go wrong, and what a user can expect, is in the [threat model](threat-model.md). The words of the domain are defined in the [ontology](ontology.md), which runs ahead of this page: none of its concepts is built yet.

## Overview

The app is called Whatshisname (#330). The page's title and heading, the API description's title and `/api/version` carry that name; the package, the command and the image are `whatshisname`, and every setting starts with `WHATSHISNAME_`.

Two programs, built and tested separately, joined by an API client generated from the server's API description:

- the **server**, a Python package (`whatshisname`) that answers HTTP under `/api`;
- the **client**, a SvelteKit application in `client/`, built to static files and rendered entirely in the browser.

The server can also serve the client's build, so that a browser loads the page and calls the API from one origin (Server, below). One image ships both that way (Image, below). The page makes two requests, for the server's version and for who is logged in, and shows the totals of a fixed example purse (Client, and Contract between server and client, below).

```
browser ── page and scripts ──> client build (vite dev server, or the server with WHATSHISNAME_CLIENT_DIR set)
browser ── JSON under /api ───> server (uvicorn, FastAPI)
```

The slice holds no data and has no database. Every request but a bare health answer, the API's description and its page needs a login ([Login](login.md), What is refused): a login session of the notebook's own OpenID Connect login, kept in memory, or, in a developer's run on loopback, a fixed name ([Login](login.md)). Nothing a user writes is stored anywhere.

## Server

`src/whatshisname/` has two packages, split by what they may import.

| Package | Holds | May import |
|---|---|---|
| `whatshisname.api` | The HTTP layer: the application factory (`app.py`), the shapes of what the API sends and receives (`schemas.py`, Pydantic models), the cache headers of the client's build (`client_files.py`), the login (`login.py`, and the notebook's own OpenID Connect login in `oidc.py` with its login sessions in `login_sessions.py`, and the defence against forged requests in `forgery.py`), and the command that starts the server (`serve.py`) | FastAPI, Pydantic, the domain package |
| `whatshisname.domain` | Domain rules. Today one: `text.fold`, the form of a name used to match and sort it (case-folded, accents removed, compatibility characters expanded) | The standard library and other domain modules |

The import rule for `domain` is written in the package's docstring and checked by `make boundary-server` (`scripts/check_boundary.py`).

`whatshisname.api.app.create_app(login)` builds a new FastAPI application each time it is called, from the login's settings; nothing is created at import. It is started by the `whatshisname` command (`whatshisname.api.serve`), the only supported way, which runs one uvicorn process with proxy headers off and without uvicorn's `Server` header, so no answer names the server software: with proxy headers on, as uvicorn's own command line has them by default, any request from loopback could set the client address the application sees with `X-Forwarded-For` ([reference](reference/uvicorn-proxy-headers.md)). The image, `make serve-api` and the browser tests all start it that way. The application answers five paths, all under `/api`, so that every path outside it is left to the client, and, under the notebook's own login, the two steps of a browser's login, `/api/login` and `/api/login/callback`, which the API description leaves out ([Login](login.md), The notebook's own login):

| Path | Answers |
|---|---|
| `GET /api/health` | `{"status": "up"}` and nothing else; the image's health check asks it, and it is the one route answered without a login (the API's description, its page and the tab's icon are the other open paths: [Login](login.md)) |
| `GET /api/me` | `{"name": "<name>"}`: the user asking, as the login named them ([Login](login.md)) |
| `GET /api/version` | `{"name": "Whatshisname", "version": "<package version>"}`, the version read from the installed package's metadata |
| `GET /api/openapi.json` | The OpenAPI description FastAPI generates from the routes and schemas |
| `GET /api/docs` | FastAPI's interactive page for the description, which loads its scripts and styles from outside hosts ([#42](https://github.com/pvliesdonk/whatshisname/issues/42)) and asks for the description under the root path (below) |

Two settings of the factory shape what a client will see:

- Trailing slashes are not redirected (`redirect_slashes=False`). A path that differs only by its trailing slash is unknown and answers 404. The reason is in the code: under `/api` the server keeps redirects to the two steps of its own login, which only a browser's navigation reaches, so that a client's call never meets one.
- The OAuth2 redirect helper page FastAPI would add at `/docs/oauth2-redirect` is switched off, because it would sit outside `/api` and nothing signs in through the interactive page.

When the environment variable `WHATSHISNAME_CLIENT_DIR` names the client's build (`client/build`), the factory serves it with FastAPI's `app.frontend()`, whose routes come after every path operation:

- a file the build holds is served as it is;
- any other GET or HEAD whose `Accept` names HTML gets the fallback page, `index.html`, with status 200. With hash routing the route is in the address's `#/` part, which the browser never sends, so this matters only for an address typed or linked without it: up to one level below the base the page loads and shows its home route; deeper, it gets the page but not its scripts, whose links are relative (Client), and stays blank;
- anything else is a 404, so a script or stylesheet missing after an update is never answered with the page, and the API client's request for an unknown `/api` path still gets the JSON 404;
- a wrong method on an API route still gets the router's 405.

A browser navigation to an unknown `/api` path gets the page too; only an address typed into a browser does that. The middleware `ClientCacheControl` (`client_files.py`) adds `Cache-Control` to each 200 or 304 outside `/api`, chosen from the answer: `public, max-age=31536000, immutable` for a file under `_app/immutable/`, whose names change with their content, unless the answer is HTML (the page, answered to a navigation under a chunk's name), and `no-cache` for everything else, the fallback page and every 304 included, so a phone revalidates it and sees a new build on its next visit. Every answer outside `/api` also carries `Vary: Accept`, since `Accept` decides between a file, the page and a 404.

A missing build directory, or one without `index.html`, stops the server from starting (`check_dir=True`). Unset, the server answers only `/api`, as the tests and `make serve-api` run it. The sources for each rule, and why the fallback is named `index.html` against SvelteKit's advice, are in the reference [A SvelteKit single-page build served by a Python server](reference/sveltekit-spa-served-by-python.md).

In front of every path, client files included, the login refuses a request without a live login session, sending a browser's page opening to log in: [Login](login.md).

Behind a proxy that strips a path prefix, `WHATSHISNAME_ROOT_PATH` names that prefix (`/tracker`), and the `whatshisname` command passes it to uvicorn as the ASGI root path, as FastAPI documents; the command does not start when it lacks its leading slash or ends with one. uvicorn then puts the prefix in front of every path, also of a request sent straight to the server, such as the image's health check; FastAPI's interactive page asks for `/tracker/api/openapi.json`, and the description lists `/tracker` as its server. The routing, `app.frontend()`, the login and `ClientCacheControl` all match on the path with the prefix taken off, by Starlette's `get_route_path`, so `/api/health` stays open and a refusal under `/api` stays JSON. Unset, nothing changes. The sources: [Serving an ASGI application under a path prefix a proxy strips](reference/asgi-root-path.md).

The server keeps no state between requests, and does no I/O beyond answering HTTP and reading the client's build.

## Client

`client/` is a SvelteKit project with `@sveltejs/adapter-static`. It is a single-page application:

- The router reads the route from the address's `#/...` part (`router: { type: 'hash' }` in `vite.config.ts`), so the browser needs the page only at its base, and every page is rendered in the browser. The page computes that base from the address it was loaded from, so one build serves at the root of a domain or under any path prefix (#262); addresses inside the app start with `#/`.
- The build (`npm run build`, output in `client/build/`) is static files plus a fallback page, `index.html`, which a server answers to a browser's navigation to any path the build does not know, so the client's router can take over, one level deep at most (the server does this when it serves the build; see Server). `make build-client` fails if the fallback page is missing. SvelteKit writes the fallback page's links to the build as absolute `/_app/...` paths; `npm run build` then runs `scripts/relative-fallback.ts`, which rewrites them to `./_app/...` and fails the build when it finds none. The name `index.html` is what FastAPI's `app.frontend()` takes; SvelteKit advises against it only for a build with a prerendered home page, and this one prerenders nothing.

What it holds:

| Place | Holds |
|---|---|
| `src/routes/` | One layout and two pages. The layout loads the theme ([The look](look.md)), sets the document title, says when the login has ended with a link to log in again, and asks who is logged in whenever the page is shown again (login, Telling the client). The page's load function asks the server for its version and for who is logged in (`/api/me`) and passes both answers on unawaited, so the page shows at once; the page shows the top bar ([The look](look.md), Top bar), whose menu holds the version, or why there is none; "Logged in as" the name, or that the server did not say on a failure other than an ended login, in a polite live region apart from the version's status; and Log out. Below the bar it shows what logging out says and the totals of a fixed example purse. The second page, `sample/[[entity]]/`, shows the screens on the sample campaign at `#/sample`, and an entity's panel at `#/sample/<id>`, over them on a phone and beside the list from 840 px, one page at both addresses so the main screen stays as it was left ([The look](look.md), Main screen, The panel and On a tablet; [reference](reference/sveltekit-hash-navigation.md)); nothing links to it |
| `src/lib/login.svelte.ts` | Whether the page's login has ended, and whether the user ended it by logging out, set by the API client's 401s and by the page's logout and read by the layout; the listener that asks again when the page is shown again; and the `#/...` place the page keeps in the tab's `sessionStorage` while it logs in again |
| `src/lib/api/` | The API client (`client.ts`): the only way the client's code reaches the server, built with `openapi-fetch` on the generated types in `generated/schema.ts`. A call answers either the value or why there is none: an ended login (401), another error status, a request that never arrived, or an answer that is not JSON; a caller may pass `onLoginEnded`, called on every 401. It stays free of Svelte and browser-only APIs |
| `src/lib/config.ts` | Settings read at build time. Today one: the API's base address, `VITE_API_BASE_URL`, or `.` when unset, so the client asks `./api/...` beside the page and under the same prefix |
| `src/lib/view/` | The top bar (`TopBar.svelte`: a title, the session button if its caller gives a session, and a menu its caller fills, if it gives one; [The look](look.md), Top bar), the session sheet that button opens (`SessionSheet.svelte`, with `dates.ts`, which shows a calendar date in the phone's format; [The look](look.md), The session sheet), the question a new entry asks a while after the latest session started (`SessionQuestion.svelte`; [The look](look.md), Asking a while later), the main screen: its lists as tabs over a row of the lists that a swipe moves, and ＋ to add an entity (`MainScreen.svelte`, with `still.ts`, which stills the tabs' animation under reduced motion, and `swipe.ts`, which follows the row) a list's rows, each a link to its entity's panel (`EntityList.svelte`; [The look](look.md), Main screen), the sheet that adds an entity (`NewEntitySheet.svelte`, in `Sheet.svelte`, the modal dialog at the bottom that every sheet shares, with `visible.ts`, which keeps it to the visual viewport, above a phone's keyboard; [The look](look.md), The sheet), an entity's panel (`EntityPanel.svelte`, with `entry.ts`, which lays an entry's text out in paragraphs, and `EntryBar.svelte`, the bar at its foot that adds to tonight's entry; [The look](look.md), The panel), and the shapes the screens take as input (`types.ts`): a list's rows, an entity's panel with its journal's entries, the campaign's sessions, the session a new entry goes into or asks about, and the number a session started now takes. What they carry that is worked out, such as a session's number or who wrote an entry, the server works out; the client works out nothing from them |
| `src/lib/sample/` | A sample campaign in those shapes (`campaign.json`, typed by `campaign.ts`), for designing and checking the screens before the API serves campaigns (#332). It is data, so no code names a list; a test holds its promises and the awkward cases a screen must survive. Only the `sample/` page shows it, and it gives way to the API's data |
| `src/lib/theme/` | The look ([The look](look.md)): `theme.css`, which the layout imports, sets m3-svelte's styles, the phone's typeface, the 44 px sizes and the reduced-motion rule on top of the theme's colours (`colours.css`), which `scripts/generate-theme.ts` generates from one seed colour |
| `src/lib/domain/` | Domain rules free of Svelte, SvelteKit and browser-only APIs. Today one: `purse.ts`, `purseTotals`, which adds up a list of signed coin changes per coin kind and refuses amounts and totals that are not exact whole numbers |
| `static/favicon.svg` | The tab's icon, the hooded stranger (#50; design page, section 12), linked from `src/app.html` as `./favicon.svg` so that it resolves under any path prefix. One SVG and no ICO or PNG: Chrome shows SVG icons from 80, Firefox from 41, Safari from 26; an older Safari shows none ([reference](reference/browser-tab-icon.md)). The server answers it without a login (login, The login layer), since Safari's engine may ask for it without the login's cookie |
| `static/manifest.webmanifest`, `static/icon-192.png`, `static/icon-512.png` | What a phone installs the notebook from (#296): the name, Whatshisname, `start_url` and `scope` `./`, which resolve against the manifest's own address and so keep the app to whatever path prefix the page is served under, `display: standalone`, the light scheme's ground as its colours, and the icon at 192 and 512 px, for any use and maskable, since the drawing fills its square: the face lies inside the circle a mask keeps (40% of the size from the centre) but for the tip of its pale rim, which reaches 40.5% ([reference](reference/web-app-install.md)). `src/app.html` links the manifest with `crossorigin="use-credentials"`, because Chrome fetches a manifest without the login's cookie otherwise; Chrome fetches the icons with it. The PNG files are rendered from `static/favicon.svg` by `scripts/render-icons.ts` and committed |
| `static/apple-touch-icon.png` | An iPhone's home-screen icon, the drawing at 180 px, Apple's size for an iPhone, linked from `src/app.html` as `./apple-touch-icon.png`; rendered by the same script. The server answers it without a login, as it does the tab's icon (login, The login layer), since Safari's engine fetches icons without the login's cookie |
| `messages/en.json` | Every text a user reads, compiled by Paraglide into `src/lib/paraglide/` (generated, not committed); components call `m.some_message()`. Only English ships, and the locale is never read from the address or a cookie |

Modules under `src/lib/` are imported as `#lib/...` (a Node subpath import in `package.json`), with the file extension. The import rule for `src/lib/domain/` is checked by `make lint-client` (the domain block of `client/eslint.config.js`) and `make boundary-client` (`client/tsconfig.domain.json`).

## Contract between server and client

The server's OpenAPI description generates the client's API types (`openapi-typescript`) into `client/src/lib/api/generated/schema.ts`, which is committed. `make api-client` regenerates it; `make contract` generates it again into a scratch file and fails on any difference, so a route or schema change on the server that the client's types do not follow fails CI. A call through `src/lib/api/client.ts` that no longer matches the server then fails the client's type check. The rules for changing the API are in the `changing-the-api` skill.

## Build and gates

Both sides are built and checked from the repository root with `make` (`make help` lists the targets; `make check` runs them all). In short:

| | Server | Client |
|---|---|---|
| Toolchain | Python 3.14, `uv` with `uv.lock` | Node.js 26, npm with `package-lock.json` |
| Lint and format | Ruff, every rule set, complexity limits from the first line | ESLint, Prettier, and stylelint on the components' styles: no colour or typeface but the theme's ([The look](look.md), The quality floor) |
| Types | mypy, strict | `svelte-check`, TypeScript strict |
| Boundary | `make boundary-server` (`scripts/check_boundary.py`) | `make boundary-client` (`tsconfig.domain.json`); its import rules run in `make lint-client`, and `client/tests/boundary/` tests both halves |
| Tests | pytest with size marks and the size guard | Vitest with size tags, the small-test guard and the warnings check; component tests in jsdom |
| Coverage floors | 90 % statements, 80 % branches, 90 % of changed lines | the same |
| References | `make references` checks the reference pages in `docs/design/reference/` | |
| Licences | `make licences` (`reuse lint`, REUSE Specification 3.3) checks that every tracked file states its copyright and licence, in a header or through `REUSE.toml` | the same job |
| SonarQube | SonarQube Cloud analyses both sides with their coverage reports, in CI only; the job fails when the quality gate does | the same job |
| Contract | `make contract` fails when the client's generated API types differ from the server's API description | the same job |
| Browser tests | | `make test-browser`, before a push whose changes reach `client/`, `src/` or a lockfile (`AGENTS.md`, Hard PR Acceptance Gates), and in CI after merge only, on `main` and on a manual run, not on a pull request (owner, [#406](https://github.com/pvliesdonk/whatshisname/issues/406)). CI runs them with `WEBKIT_IN_DOCKER=1`, so that WebKit runs in Playwright's own image and installs no system packages: Playwright starts the server and the built page, with a developer's fixed name on loopback, then checks in Chromium on an Android phone (Pixel 7) and in WebKit on an iPhone (iPhone 17) that the page's menu shows the server's version and that name and nothing is wider than the screen, and holds each state the client shows to the quality floor in light and dark: 44 px touch targets, 16 px fields, keyboard focus with a visible ring, no WCAG 2.2 A or AA violation axe finds, and no motion under reduced motion ([The look](look.md), The quality floor). A second server serves `client/build` itself, as the image does, behind `e2e/prefix-proxy.ts`, which mounts it under `/tracker` like an operator's proxy; the page must show the version and the name there too and ask for nothing outside `/tracker/` |
| Dependency audit | `make audit-server` (`uv audit`) | `make audit-client` (`npm audit`) |
| Secrets | `make secrets` (gitleaks, in Docker) scans the commits the branch adds | the same job |
| Renovate settings | `make check-renovate` validates `renovate.json5` | the same job |
| Pull-request title | `make pr-title` checks it is a conventional commit, on pull requests only | the same job |
| Sign-off | `make sign-off` checks that every commit of a pull request, merges aside, is signed off by its author; in CI on pull requests only | the same job |

CI (`.github/workflows/ci.yml`) runs one job per gate and side on every pull request and on `main`, the browser tests on `main` only; the jobs that cover both sides run once. The job `CI Success` passes only when all of them did, except that it accepts by name the browser tests skipped on a pull request, and the pull-request title and sign-off skipped elsewhere. It is the check the branch rules on `main` require, so a break the browser tests find on `main` keeps the image from being published (Image, below). CodeQL (`codeql.yml`) runs beside CI, and the branch rules refuse a merge while it reports an error or a high or critical security alert (`docs/contribute/repository-protection.md`).

## Image

`Dockerfile` builds one image in three stages: the client's build (Node from `client/.node-version`, `npm ci`, `npm run build`), the server installed with its locked dependencies into a virtual environment as a wheel (Python from `.python-version`, uv inside `pyproject.toml`'s `required-version`), and a runtime stage that holds only that environment and the client's build. Every base image is pinned by digest, and Renovate's `dockerfile` manager moves tag and digest in a group of its own that waits for a person; CI builds and checks the image on that pull request, because it changes the `Dockerfile`.

The runtime stage sets `WHATSHISNAME_CLIENT_DIR=/app/client` and starts exactly one uvicorn process on port 8000 through the `whatshisname` command, as decision [0003](../decisions/0003-single-server-process.md) requires, as an unprivileged user (uid 10001). Its health check asks for `/api/health` from inside the container. `.dockerignore` lets in only what the stages copy.

`compose.yaml` is the example to run it from. It publishes no port, so only a reverse proxy on the same network reaches it (threat model, T10), and it runs the container read-only, with every capability dropped and no new privileges. `make image` builds the image; `make image-check` starts the compose example, waits for the health check, asks from inside the container for the API description, for `/api/version` and for `/` as a browser navigation (a 303 to log in), asks the application in process, behind a developer's fixed name, for the page, which must be the build's `index.html`, and stops it; it then starts the image with `WHATSHISNAME_DEV_USER` and expects it to refuse (threat model, T13). Given `IMAGE=<tag>`, it checks that image as it is, with `--no-build --pull never`; without it, it builds `whatshisname:local` first.

CI's `image` job always runs and first decides whether there is anything to build (`scripts/image_inputs.py`): on a pull request, when the recipe changes (`Dockerfile`, `.dockerignore`, `compose.yaml`, `.python-version`, `client/.node-version`, `Makefile`, the CI workflow or the script); on `main`, when anything that goes into the image changes, read from `.dockerignore`'s allow lines; on a manual run of the workflow, always. It builds with build-push-action into the runner's Docker, reading the shared `gha` cache only on pull requests, because other jobs on `main` run dev-only dependencies that could write to it; it then runs `make image-check IMAGE=whatshisname:ci`, and on `main` saves that image as an artifact for publishing. A job with nothing to build reports success, so `CI Success` needs no exception for it. The `publish` job then pushes that same image to `ghcr.io/pvliesdonk/whatshisname` as `edge` and `sha-<commit>`. It runs only on `main` (a merge or a manual run), only after `CI Success`, and only when the image job built something, and it is the one job with `packages: write`, using the job's `GITHUB_TOKEN`. `sha-<commit>` is always pushed; `edge` only moves forward: it stays when it already carries a newer commit of `main` (its `org.opencontainers.image.revision` label), as after a later merge whose gates finished first or a re-run of an older run. Runs queue in one concurrency group, and a run still waiting when a newer one arrives is replaced, so its `sha-` tag is never pushed. When a gate fails on `main`, nothing is published, and a later merge that changes nothing in the image does not catch up; a manual run of the workflow on `main` does (`gh workflow run ci.yml --ref main`). The package is public, like the repository it is linked to, from its first publish on, so the host pulls without a login. The image runs under a path prefix: the operator's proxy strips the prefix before passing a request on, and redirects the prefix without its trailing slash (`/tracker`) to the one with it (`/tracker/`), since the page resolves its links against its own address. The page needs no setting for it; `WHATSHISNAME_ROOT_PATH` (Server) makes the API's documentation page and description name the prefix. There are no versioned tags until First release (#11), and old builds are not pruned yet (#257). The evidence is in the reference [Building, checking and publishing the server's container image](reference/container-image-ci.md). The package's name comes from the repository's (`ghcr.io/${{ github.repository }}`), not from the code; what renaming the repository does to it is in [Renaming a GitHub repository](reference/github-repository-rename.md).

`compose.yaml` runs `${WHATSHISNAME_IMAGE:-ghcr.io/pvliesdonk/whatshisname:edge}` and no longer builds; `docker compose up --detach --pull always` brings the newest build into use, and naming a `sha-` tag goes back.

## Not built yet

Tests generated from the API description ([#22](https://github.com/pvliesdonk/whatshisname/issues/22)) belong to the "Storage and the API" milestone, which designs how the domain is stored and the conventions every route follows before any product milestone adds a route. The product's own parts (the domain's tables and routes, live updates, pictures) belong to that milestone and the ones after it in [the roadmap](roadmap.md).
