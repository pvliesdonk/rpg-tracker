---
name: changing-the-api
description: Use when adding, changing or removing a route, a request or response shape, or an operation id in the server's API (src/rpg_tracker/api/), or when the CI job "Contract (API client)" or `make contract` fails.
---

<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->

# Changing the API

The client reaches the server only through types generated from the server's API description, committed in `client/src/lib/api/generated/schema.ts`. `make contract` regenerates them and fails on any difference, so every API change lands together with the client change that follows it.

## Steps

1. Change the server in `src/rpg_tracker/api/`, test first. Every route lives under `/api/`.
2. Name the route function for what the client will call it: its name is the operation id (`read_version`), and two routes with one name fail the tests.
3. Run `make api-client`. Never edit `schema.ts` by hand.
4. Read the diff of `schema.ts`: it is the API change as the client sees it. A removed or renamed field there breaks every client that still reads it.
5. Follow the change in the client:
   - Add or change the call in `client/src/lib/api/client.ts`, the one module that calls the server. Name the call after the operation id (`readVersion`), and give back an `Answer` rather than throwing.
   - Export from there any type a page needs; other code does not import `openapi-fetch` or `generated/`, and lint refuses it.
   - A page gets its data in its load function, through the `fetch` SvelteKit hands it: `createApi({ baseUrl: apiBaseUrl(), fetch })`.
6. Run `make check`; it includes `make contract`. Commit `schema.ts` with the server change, in the same pull request.

## When `make contract` fails

It prints the difference between the committed types and the generated ones. Run `make api-client`, check the diff as in step 4, and commit it. If the difference is in a file you did not mean to change, the server changed: find out which commit changed it before committing the result.

## Where things are

- `scripts/export_openapi.py`: writes the API description from the application, with no server running.
- `Makefile`, `api-client` and `contract`: run the export and the generator (`openapi-typescript`), and add the header lines.
- `client/src/lib/config.ts`: the API's base address, `VITE_API_BASE_URL` at build time, or the page's own origin when unset.
- `make serve-api` and `make serve-client`: the server, and the client's dev server, which passes `/api` on to `API_PROXY_TARGET` (default `http://127.0.0.1:8000`, where `make serve-api` listens).
