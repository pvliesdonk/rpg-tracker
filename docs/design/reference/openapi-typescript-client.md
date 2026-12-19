---
type: Reference
title: The API client's generated types and openapi-fetch
description: How openapi-typescript turns the server's OpenAPI description into the client's schema.ts, and how openapi-fetch calls the server with those types and reports what came back.
subject_version: "openapi-typescript 7.13.0, openapi-fetch 0.17.0, on Node 26.13 and TypeScript 6"
valid_for: "openapi-typescript 7.x, openapi-fetch 0.17.x"
generated:
  by: process:researching-references
  at: 2026-12-18T10:30:00+00:00
stale_after: 2027-06-18T10:30:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T11:00:00+00:00
  - by: process:researching-references
    at: 2026-12-19T14:00:00+00:00
status: stable
sources:
  - id: ots-intro
    title: openapi-typescript docs, Introduction
    resource: https://openapi-ts.dev/introduction
    accessed: 2026-12-18
  - id: ots-cli
    title: openapi-typescript docs, CLI (flags)
    resource: https://openapi-ts.dev/cli
    accessed: 2026-12-18
  - id: ots-source
    title: openapi-typescript 7.13.0 source, src/index.ts and src/transform/ (path-item-object, schema-object; read as dist/ in client/node_modules)
    resource: https://github.com/openapi-ts/openapi-typescript/tree/openapi-typescript%407.13.0/packages/openapi-typescript/src
    accessed: 2026-12-18
  - id: ots-changelog
    title: openapi-typescript CHANGELOG.md (read in client/node_modules)
    resource: https://github.com/openapi-ts/openapi-typescript/blob/openapi-typescript%407.13.0/packages/openapi-typescript/CHANGELOG.md
    accessed: 2026-12-18
  - id: ofetch-intro
    title: openapi-fetch docs, Introduction
    resource: https://openapi-ts.dev/openapi-fetch/
    accessed: 2026-12-18
  - id: ofetch-api
    title: openapi-fetch docs, API (createClient options)
    resource: https://openapi-ts.dev/openapi-fetch/api
    accessed: 2026-12-19
  - id: ofetch-source
    title: openapi-fetch 0.17.0 source, src/index.js and src/index.d.ts (read in client/node_modules)
    resource: https://github.com/openapi-ts/openapi-typescript/blob/openapi-fetch%400.17.0/packages/openapi-fetch/src/index.js
    accessed: 2026-12-19
  - id: ofetch-changelog
    title: openapi-fetch CHANGELOG.md (read in client/node_modules)
    resource: https://github.com/openapi-ts/openapi-typescript/blob/openapi-fetch%400.17.0/packages/openapi-fetch/CHANGELOG.md
    accessed: 2026-12-18
---

# The API client's generated types and openapi-fetch

This page records what `openapi-typescript` writes into `client/src/lib/api/generated/schema.ts` from the server's OpenAPI description, and what `openapi-fetch` does when the client calls the server with those types: how a call is addressed, and what it gives back for each kind of answer. It leaves out the generator's options this project does not pass, openapi-fetch's middleware other than `onResponse`, request bodies and query serialisers, none of which the client uses yet. `client/src/lib/api/client.ts` and the `Makefile`'s `api-client` and `contract` targets depend on it, and so does the `changing-the-api` skill.

## Scope

- Covers: the interfaces the generator emits, how an operation id is used, optional and required properties, OpenAPI versions, the header, whether the output is stable; openapi-fetch's addressing, result object, and its handling of error statuses, network failures, non-JSON and empty bodies, `baseUrl` and `fetch`.
- Does not cover: generator flags beyond `--default-non-nullable`, openapi-fetch middleware other than `onResponse`, `parseAs` values other than the default, request bodies and parameters as sent.
- Depended on by: `client/src/lib/api/client.ts` (`createApi`, `readVersion`), `client/src/routes/+page.ts`, `Makefile` (`generate-api-schema`, `api-client`, `contract`), `client/eslint.config.js` (the restricted imports), `.agents/skills/changing-the-api/SKILL.md`.

The client's own tests are Vitest tests, which `[pins: ...]` cannot name (the checker accepts only pytest paths). Where one asserts a claim, it is named in prose: "asserted by" and the test's title in `client/src/lib/api/client.test.ts`.

## Claims

### What the generator writes

- openapi-typescript reads OpenAPI 3.0 and 3.1; OpenAPI 2.x is supported only by versions 5.x and earlier. [source: ots-intro] Given a `swagger: "2.0"` document, 7.13.0 stops with "Unsupported Swagger version: 2.x. Use OpenAPI 3.x instead." [observed: the generator on a scratch two-line Swagger 2.0 document in a temporary directory] The server's description is OpenAPI 3.1.0. [observed: uv run python -m scripts.export_openapi at d7305b7]
- The output always declares `paths`, `webhooks`, `components`, `$defs` and `operations`, even when the document has no webhooks or `$defs` (then each is `Record<string, never>`), and `components` lists all its sections, `never` where empty. [observed: the generator on the server's description at d7305b7, whose output is the committed schema.ts less its two header lines]
- Each path item under `paths` lists all eight methods; those the document lacks are `?: never`. [observed: the same run]
- An operation with an `operationId` is written once, under that id as a key of `operations`, and its method under `paths` is a reference to it, such as `get: operations["read_version"]`. An operation without one is written inline under `paths`. [source: ots-source] (path-item-object, the `operationId` branch) [observed: a scratch 3.1 document with one operation of each kind] The server's ids are its route functions' names. [pins: tests/api/test_app.py::test_an_operation_id_is_the_name_of_its_route_function]
- Two operations with one `operationId` are both written as `operations` keys without any warning from the generator, and TypeScript then fails on the file with TS2300, "Duplicate identifier". [observed: the generator and tsc --strict on a scratch document with two operations named alike] The server already turns FastAPI's duplicate-id warning into a test failure (`filterwarnings = ["error"]` in `pyproject.toml`). [pins: tests/api/test_app.py::test_two_routes_with_one_function_name_are_warned_about]
- Renaming an operation id changes only the `operations` key and the reference to it; a call by path, `api.GET('/api/version')`, still type-checks. [observed: the server's description with read_version renamed by sed, regenerated, and a two-line caller checked with tsc --strict]
- The file starts with a comment that says it "was auto-generated by openapi-typescript" and asks for no direct changes. [source: ots-source] (`COMMENT_HEADER` in src/index.ts) The `Makefile` puts the two SPDX lines in front of it.

### Optional, required and default

- A property listed in its schema's `required` is required; one not listed is optional (`?`). A 3.1 `anyOf` with `null`, and a 3.0 `nullable: true`, add `| null` to the type without making the property required. [observed: scratch 3.1 and 3.0 documents in a temporary directory]
- `--default-non-nullable` defaults to `true` in 7.x, and makes a property with a `default` required (no `?`). The docs except parameters from it. [source: ots-cli] (Flags) [source: ots-changelog] (7.0.0, "Breaking", `defaultNonNullable` now defaults to `true`) The project passes no flag, so the default applies.
- The exception is decided by where the generator is in the document, not by how a schema is used: a property with a default stays optional only when written under `parameters`, `requestBody` or `requestBodies`. [source: ots-source] (schema-object, the `optional` test on `options.path`) A schema in `components/schemas` that an operation's request body references is written with its defaulted property required, so the client has to send it. [observed: a scratch 3.1 document whose `Thing` has `size` with `default: 1`, used as a request body through `$ref`; output `size: number`, and `size?: number` with `--default-non-nullable=false`]

### Is the output stable

- The same document, generated twice by the same version, gives byte-identical output, and the description of d7305b7 gives exactly the committed schema.ts. [observed: two runs on the server's description compared with cmp, and diff against schema.ts less its header, at d7305b7]
- Paths are written in the document's order, not sorted (the CLI's `--alphabetize` sorts, and is not passed). [observed: a scratch document with `/b` before `/a` kept that order] [source: ots-cli] (Flags) So moving routes around in the server changes `schema.ts` with no change to the API.
- A generator release can change the output for an unchanged document: 7.10.1 fixed multi-line JSDoc comments, and 7.7.2 stopped removing `null` from a type with a default. [source: ots-changelog] (7.10.1, 7.7.2) A `make contract` failure after a Renovate bump of `openapi-typescript` can therefore come from the generator, not from the server.
- openapi-typescript declares a peer dependency on TypeScript `^5.x`; `client/package.json` overrides it with the project's TypeScript 6. The output under TypeScript 6 matched the committed file. [observed: client/node_modules/openapi-typescript/package.json, and the d7305b7 diff above] There is no `redocly.yaml`, so no configuration file changes the output. [observed: ls of the repository root and client/]

### How openapi-fetch calls the server

- A call is addressed by path and method: `GET(path, init)`, `POST(...)` and so on, where the path must match a key of `paths` literally. There is no call by operation id. [source: ofetch-intro] (Basic usage) [source: ofetch-source] (the methods `createClient` returns)
- The URL is `baseUrl` followed by the path, with one trailing slash taken off `baseUrl`. [source: ofetch-source] (`createFinalURL`, `removeTrailingSlash`) Asserted by `asks the version route at the base address`.
- `fetch` defaults to `globalThis.fetch`, and openapi-fetch calls it with a `Request` it built, plus a second argument that is `undefined` unless `requestInitExt` is set under Node. [source: ofetch-source] (`coreFetch`) [source: ofetch-api] (Options) The typed option is `(input: Request) => Promise<Response>`, which `ApiOptions.fetch` in client.ts repeats. [source: ofetch-source] (index.d.ts, `ClientOptions`)
- `createClient`'s `headers` option is merged into every request's headers, before the call's own `headers` and `params.header`, a later value replacing an earlier one and `null` removing one. [source: ofetch-source] (`coreFetch`, `mergeHeaders`) Asserted by `marks every call as the notebook's own`.
- The `Request` is built with the global `Request` before `fetch` is called, so with `baseUrl: ''` the URL is relative. Under Node that throws a TypeError ("Failed to parse URL") before the given `fetch` runs. [observed: a Node 26 script calling the installed openapi-fetch with baseUrl ''] In a browser the Fetch standard resolves a relative URL against the page's base URL; that this holds for the client's own-origin default is [unverified]: a Playwright run of the built client against the server would settle it. Since #262 the client's default is `baseUrl: '.'`, so it asks `./api/...`; in Chromium that resolves against the page, at the root and under `/tracker/`, asserted by both tests in `client/e2e/page.spec.ts`.

### What a call gives back

- Every method resolves to `{ data, error, response }`: `data` for a 2xx, `error` for a 4xx, 5xx or default response, and `response` the original `Response`. [source: ofetch-intro] (Basic usage) The type makes `data` and `error` exclusive. [source: ofetch-source] (index.d.ts, `FetchResponse`)
- A non-2xx answer does not throw. Its body is read as text and parsed as JSON when it can be, else kept as the text. [source: ofetch-source] (`coreFetch`, "handle errors") [observed: a Node 26 script: a 404 JSON body gave the object, a 502 text body gave the string] Asserted by `names the status when the server answers with an error` and `names the status of an error whose body is not JSON`.
- `error` is not a reliable test for failure: a non-2xx answer to a HEAD, or with `Content-Length: 0` (not chunked), gives `error: undefined`, and an empty body without a length gives the empty string. [source: ofetch-source] (`coreFetch`, "handle empty content") `response.ok` is the test that always holds, and client.ts uses it.
- A failure of `fetch` itself is thrown as it came, after any `onError` middleware. [source: ofetch-source] (`coreFetch`, the `catch` around `fetch`) [observed: a fetch rejecting with TypeError gave a thrown TypeError] Asserted by `says the server could not be reached when the request fails`.
- A 2xx answer with status 204, to a HEAD, or with `Content-Length: 0` (not chunked) gives `data: undefined` without reading the body. [source: ofetch-source] (`coreFetch`, "handle empty content") [source: ofetch-changelog] (0.17.0, chunked) A 2xx with no `Content-Length` and an empty body also gives `data: undefined`. [source: ofetch-changelog] (0.15.2) [observed: a Node 26 script, for 204, an empty 200, and a 200 with Content-Length 0] Asserted by `says the answer was unreadable when a success is empty`.
- A 2xx whose body is not JSON makes the call reject with a SyntaxError, whatever its `Content-Type`: with no `Content-Length` from `JSON.parse` on the text, with one from `response.json()`. [source: ofetch-source] (`getResponseData`) [observed: a Node 26 script, an HTML 200 with and without Content-Length, both SyntaxError] This is what client.ts's comment says. Asserted by `says the answer was unreadable when a success is not JSON`, for the case without a length only.
- Middleware is an object with `onRequest()`, `onResponse()` and `onError()`, registered with `client.use(...)` and removed with `client.eject(...)`; `onResponse` returning `undefined` leaves the response untouched. [source: ofetch-api] (Middleware)
- `onResponse` runs after the `fetch` the client was given (the default `globalThis.fetch` or one passed to `createClient`), for every response whatever its status; error statuses are meant to be checked there, since `onError` sees only a failure of `fetch` itself. [source: ofetch-source] (`coreFetch`, the loop over `onResponse` after `fetch`; read in the installed 0.17.0 `dist/index.mjs` on 19 December 2026) [source: ofetch-api] (Middleware, Error Handling) Asserted by `is told when any call is answered 401` and `is not told about any other answer` (`client/src/lib/api/client.test.ts`).
- A 2xx whose body is the JSON `null` gives `data: null`, which client.ts's `data === undefined` test lets through as a success. [observed: a Node 26 script with a 200 body of null]

## Where this project departs from the subject

- client.ts gives back an `Answer` and never throws, unlike openapi-fetch, which throws on a network failure and on a non-JSON success. It tells the two apart by `instanceof SyntaxError`; a failure of `fetch` that is itself a SyntaxError would read as unreadable.
- The generator's raw output is never committed as written: the `Makefile` adds the SPDX header in front of the generator's own (`docs/design/reference/reuse.md`).

## Not covered

- Whether a relative `baseUrl` resolves against the page in browsers other than Chromium, which the browser tests run (`client/e2e/page.spec.ts`).
- How FastAPI's input and output schemas (`-Input`, `-Output` names) meet the defaulted-property rule above; a server model with a default and a request body would settle it.
- `parseAs`, request bodies, path and query serialisation: the client does not use them yet. Of the middleware it uses only `onResponse`.
