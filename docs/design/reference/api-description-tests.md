---
type: Reference
title: Tests generated from an OpenAPI description, and checks on the description itself
description: What Schemathesis checks, finds and misreports against an in-process FastAPI application, what its stateful tests and seeds need, which API conventions a linter or a pytest walk can check, and what oasdiff reports as breaking.
subject_version: "Schemathesis 4.36.5 with Hypothesis 6.177.1 and 6.177.3 and FastAPI 0.168; Spectral 6.17.1, Redocly CLI 2.98.0, vacuum 0.43.2, oasdiff 1.46.0"
valid_for: "Schemathesis 4.x, Spectral 6.x, Redocly CLI 2.x, vacuum 0.43, oasdiff 1.x"
generated:
  by: process:researching-references
  at: 2026-12-22T21:26:22+01:00
verified:
  - by: process:researching-references
    at: 2026-12-22T21:33:56+01:00
  - by: process:researching-references
    at: 2026-12-22T21:43:16+01:00
stale_after: 2027-06-22T00:00:00+00:00
status: stable
sources:
  - id: st-pypi
    title: "Schemathesis on PyPI (4.36.5: licence, Python versions, dependencies, release dates)"
    resource: https://pypi.org/pypi/schemathesis/json
    accessed: 2026-12-22
  - id: st-index
    title: "Schemathesis 4.36.5, documentation home (supported specifications)"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/index.md
    accessed: 2026-12-22
  - id: st-changelog
    title: "Schemathesis 4.36.5, CHANGELOG"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/CHANGELOG.md
    accessed: 2026-12-22
  - id: st-checks
    title: "Schemathesis 4.36.5, Checks reference"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/reference/checks.md
    accessed: 2026-12-22
  - id: st-config
    title: "Schemathesis 4.36.5, Configuration reference"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/reference/configuration.md
    accessed: 2026-12-22
  - id: st-python-apps
    title: "Schemathesis 4.36.5, Testing Python Apps"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/guides/python-apps.md
    accessed: 2026-12-22
  - id: st-pytest
    title: "Schemathesis 4.36.5, How Schemathesis Integrates with Pytest"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/explanations/pytest.md
    accessed: 2026-12-22
  - id: st-stateful
    title: "Schemathesis 4.36.5, Understanding Stateful Testing"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/explanations/stateful.md
    accessed: 2026-12-22
  - id: st-stateful-guide
    title: "Schemathesis 4.36.5, Customizing Stateful Testing"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/guides/stateful-testing.md
    accessed: 2026-12-22
  - id: st-data
    title: "Schemathesis 4.36.5, data generation"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/explanations/data-generation.md
    accessed: 2026-12-22
  - id: st-dictionaries
    title: "Schemathesis 4.36.5, Fuzz Dictionaries"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/guides/fuzz-dictionary.md
    accessed: 2026-12-24
  - id: st-hooks
    title: "Schemathesis 4.36.5, Hooks reference"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/reference/hooks.md
    accessed: 2026-12-24
  - id: st-schemas-src
    title: "Schemathesis 4.36.5 source, specs/openapi/schemas.py and specs/openapi/coverage/_operation.py (undeclared methods)"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/src/schemathesis/specs/openapi/schemas.py
    accessed: 2026-12-24
  - id: st-extending
    title: "Schemathesis 4.36.5, Extending Schemathesis (hooks)"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/guides/extending.md
    accessed: 2026-12-22
  - id: st-auth
    title: "Schemathesis 4.36.5, API Authentication"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/guides/auth.md
    accessed: 2026-12-22
  - id: st-triage
    title: "Schemathesis 4.36.5, Triaging Failures"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/guides/triage.md
    accessed: 2026-12-22
  - id: st-comparison
    title: "Schemathesis 4.36.5, Schemathesis Next to Other API Tools"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/explanations/comparison.md
    accessed: 2026-12-22
  - id: st-asgi-src
    title: "Schemathesis 4.36.5 source, src/schemathesis/python/asgi.py"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/src/schemathesis/python/asgi.py
    accessed: 2026-12-22
  - id: st-cicd
    title: "Schemathesis 4.36.5, CI/CD guide"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/docs/guides/cicd.md
    accessed: 2026-12-22
  - id: st-checks-src
    title: "Schemathesis 4.36.5 source, src/schemathesis/specs/openapi/checks.py"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/src/schemathesis/specs/openapi/checks.py
    accessed: 2026-12-22
  - id: st-builder-src
    title: "Schemathesis 4.36.5 source, generation/hypothesis/builder.py (which seed is applied)"
    resource: https://github.com/schemathesis/schemathesis/blob/v4.36.5/src/schemathesis/generation/hypothesis/builder.py
    accessed: 2026-12-22
  - id: fa-routing
    title: "FastAPI 0.168.3 source, fastapi/routing.py (body parsing in get_request_handler)"
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/fastapi/routing.py
    accessed: 2026-12-22
  - id: cats
    title: "CATS 16.0.1, README"
    resource: https://github.com/Endava/cats/blob/cats-16.0.1/README.md
    accessed: 2026-12-22
  - id: evomaster
    title: "EvoMaster 6.3.0, README"
    resource: https://github.com/WebFuzzing/EvoMaster/blob/v6.3.0/README.md
    accessed: 2026-12-22
  - id: restler
    title: "RESTler, repository and README"
    resource: https://github.com/microsoft/restler-fuzzer
    accessed: 2026-12-22
  - id: dredd
    title: "Dredd, repository (archived) and README"
    resource: https://github.com/apiaryio/dredd
    accessed: 2026-12-22
  - id: openapi-core
    title: "openapi-core on PyPI (0.23.1: extras and their version ranges)"
    resource: https://pypi.org/pypi/openapi-core/json
    accessed: 2026-12-22
  - id: openapi-core-readme
    title: "openapi-core 0.23.1, README"
    resource: https://github.com/python-openapi/openapi-core/blob/0.23.1/README.md
    accessed: 2026-12-22
  - id: spectral-npm
    title: "@stoplight/spectral-cli on the npm registry (6.17.1)"
    resource: https://registry.npmjs.org/@stoplight/spectral-cli
    accessed: 2026-12-22
  - id: spectral-readme
    title: "Spectral 6.17.1, README"
    resource: https://github.com/stoplightio/spectral/blob/v6.17.1/README.md
    accessed: 2026-12-22
  - id: redocly-npm
    title: "@redocly/cli on the npm registry (2.98.0)"
    resource: https://registry.npmjs.org/@redocly/cli
    accessed: 2026-12-22
  - id: redocly-readme
    title: "Redocly CLI 2.98.0, README"
    resource: https://github.com/Redocly/redocly-cli/blob/@redocly/cli@2.98.0/README.md
    accessed: 2026-12-22
  - id: redocly-install
    title: "Redocly CLI 2.98.0, installation"
    resource: https://github.com/Redocly/redocly-cli/blob/@redocly/cli@2.98.0/docs/@v2/installation.md
    accessed: 2026-12-22
  - id: redocly-rules
    title: "Redocly CLI 2.98.0, configurable rules"
    resource: https://github.com/Redocly/redocly-cli/blob/@redocly/cli@2.98.0/docs/@v2/rules/configurable-rules.md
    accessed: 2026-12-22
  - id: redocly-usage
    title: "Redocly CLI 2.98.0, usage data"
    resource: https://github.com/Redocly/redocly-cli/blob/@redocly/cli@2.98.0/docs/@v2/usage-data.md
    accessed: 2026-12-22
  - id: redocly-diff
    title: "Redocly CLI 2.98.0, diff rules"
    resource: https://github.com/Redocly/redocly-cli/blob/@redocly/cli@2.98.0/docs/@v2/rules/diff-rules.md
    accessed: 2026-12-22
  - id: vacuum-npm
    title: "@quobix/vacuum on the npm registry (0.43.2)"
    resource: https://registry.npmjs.org/@quobix/vacuum
    accessed: 2026-12-22
  - id: vacuum-readme
    title: "vacuum 0.43.2, README"
    resource: https://github.com/daveshanley/vacuum/blob/v0.43.2/README.md
    accessed: 2026-12-22
  - id: oasdiff-release
    title: "oasdiff 1.46.0, release and binaries"
    resource: https://github.com/oasdiff/oasdiff/releases/tag/v1.46.0
    accessed: 2026-12-22
  - id: oasdiff-breaking
    title: "oasdiff 1.46.0, Breaking Changes and Changelog"
    resource: https://github.com/oasdiff/oasdiff/blob/v1.46.0/docs/BREAKING-CHANGES.md
    accessed: 2026-12-22
  - id: oasdiff-31
    title: "oasdiff 1.46.0, OpenAPI 3.1 Support"
    resource: https://github.com/oasdiff/oasdiff/blob/v1.46.0/docs/OPENAPI-31.md
    accessed: 2026-12-22
  - id: openapi-changes
    title: "openapi-changes 0.6.0, README"
    resource: https://github.com/pb33f/openapi-changes/blob/v0.6.0/README.md
    accessed: 2026-12-22
---

# Tests generated from an OpenAPI description, and checks on the description itself

What a tool can test by reading an OpenAPI description and calling the server,
which conventions can be checked by reading the description alone, and what
reports a breaking change between two descriptions. How FastAPI builds the
description is in [its own page](fastapi-openapi.md); Hypothesis itself is in
[property tests and coverage](python-property-and-coverage-testing.md).

## Scope

- Covers: Schemathesis and its alternatives; its checks, stateful tests,
  seeds, headers and exclusions; the linters Spectral, Redocly CLI and vacuum
  against a pytest walk over the application; oasdiff.
- Does not cover: load tests, security scanners, GraphQL and gRPC, consumer-driven contracts (Pact).
- Depended on by: the API design of issue #391, and
  `tests/api/test_generated_requests.py` (#22), described in
  [Testing](../testing.md).

## How the observations were made

- **Real application:** `create_app(DevLogin(name="alice"))`, four operations.
  `DevLogin` was the package's login under a fixed name; since #442 that is
  `FixedNameLogin` in `scripts/developer_server.py`.
- **Scratch application:** FastAPI routes for a list (`limit`, opaque
  `cursor`), create, read, change and delete of an item under `/api/items`;
  UUID path parameter; a required `If-Match` on PATCH, answered 412 when
  stale; RFC 9457 errors as `application/problem+json`, declared per status;
  strict Pydantic input with `extra="forbid"`; an in-memory dict as store;
  this repository's `RefuseForgedRequests` in front.
- **Run:** Python 3.15.2, Schemathesis 4.36.5, Hypothesis 6.177.3, pytest
  9.2.0, FastAPI 0.168.3, Pydantic 2.14.4, added with `uv run --with` to the
  locked versions, using this repository's `pyproject.toml` (warnings are
  errors) and its size guard, 22 December 2026. "The scratch run" below
  means `@schema.parametrize()` with `case.call_and_validate(headers=...)`
  and 100 examples, unless it says otherwise.
- **The notebook's own tests:** `tests/api/test_generated_requests.py`, 24
  December 2026: fourteen operations, Python 3.15.3, Hypothesis 6.177.1,
  FastAPI 0.168.4, the same Schemathesis. "The notebook's run" below means
  these.

## Claims

### Schemathesis: state of the project

- Version 4.36.5 of 22 December 2026; MIT; Python 3.11 or later, with a
  classifier for 3.15; it requires `hypothesis>=6.130.12,<7` and
  `pytest>=8.4,<10`. [source: st-pypi]
- It released nine times between 7 and 22 December 2026; the fixes include
  false positives and requests that differed for one seed. [source: st-pypi]
  [source: st-changelog]
- It reads OpenAPI 2.0, 3.0, 3.1 and 3.2. [source: st-index]
- It installed beside this repository's locked versions with 27 packages in
  the added layer, `requests` and `werkzeug` among its requirements, and no
  run raised a warning under `filterwarnings = ["error"]`. [source: st-pypi]
  [observed: every run on this page]
- Locked in the `dev` group it added 14 packages to `uv.lock`, itself
  included, and `tomli`, which only Python below 3.15 needs. All are MIT, BSD
  or Apache-2.0, but for Hypothesis and `certifi`, which are MPL-2.0.
  [observed: 24 December 2026, the installed packages' metadata]

### Running in process, and the test sizes

- `schemathesis.openapi.from_asgi(path, app)` loads the description from the
  application and calls it with no server; `@schema.parametrize()` makes one
  pytest test per operation. [source: st-python-apps] [source: st-pytest]
- It runs the application in an event loop on a thread of its own
  (`start_blocking_portal`), one for all applications, and starts the
  lifespan at load. [source: st-asgi-src] [source: st-python-apps]
- With the description loaded at import, a test marked `small` passes the size
  guard: the thread already runs before the guard is on. The guard also misses
  the worker thread of a `def` route, started from that other thread. Loaded
  in a fixture (`schemathesis.pytest.from_fixture`), a small test fails the
  guard on the thread, or first on a socket that `urllib3` opens when it is
  first imported. [observed: real application both ways; a one-route
  application whose `def` route recorded `AnyIO worker thread`]
- `schemathesis.python.asgi.ASGIClient(app)` is a `requests.Session` that
  calls an application in process, for `case.call(session=...)`. Entered with
  `with` it starts the lifespan; not entered it does not.
  [source: st-python-apps] [source: st-asgi-src] With a description from
  `from_dict`, nothing of the application is then started at import, and each
  test can have an application of its own.
  [pins: tests/api/test_generated_requests.py::test_every_answer_is_one_the_description_has]
- It asks for no network: the notebook's run passes in a network namespace
  without interfaces (`unshare -rn`). Its documentation and source name no
  telemetry. [observed: 24 December 2026; a search for "telemetry", "usage
  data" and "analytics" in the source of 4.36.5]
- Schemathesis reads the route handlers' source and uses its literal values
  as test data; `[analysis.constants] enabled = false` stops it.
  [source: st-python-apps]
- Not run by `@schema.parametrize()`, only by the `st run` command: the
  stateful phase, reuse of ids from earlier answers, and the baseline file of
  known failures. [source: st-pytest] `st run --app module:factory` also runs
  in process. [source: st-python-apps]
- Hypothesis writes `.hypothesis/` in the working directory, with its own
  `.gitignore`; `st run` also writes `.schemathesis/`. [observed: after the
  runs] With `generation.database = "none"` no example is kept there, and the
  folder holds only Hypothesis's own caches (`constants`, `unicode_data`).
  [source: st-config] [observed: the notebook's run]

### The checks

All are on by default except `max_response_time`. [source: st-checks]

| Check | Fails when |
| --- | --- |
| `not_a_server_error` | the answer is 5xx |
| `status_code_conformance` | the status is not declared and there is no `default` |
| `content_type_conformance` | the media type is missing, malformed or not declared |
| `response_headers_conformance` | a declared required header is missing or breaks its schema |
| `response_schema_conformance` | the body breaks its schema, `format` included |
| `negative_data_rejection` | data that breaks the description is accepted |
| `positive_data_acceptance` | data that fits the description is refused |
| `missing_required_header` | a call without a declared required header is accepted |
| `unsupported_method` | an undeclared method gets no 405, or a 405 without `Allow` |
| `allow_header_conformance` | `Allow` on OPTIONS differs from the declared methods |
| `use_after_free` | a deleted resource still answers (stateful only) |
| `ensure_resource_availability` | a created resource is 404 (stateful only) |
| `ignored_auth` | an operation that declares security answers without valid credentials |
| `object_level_authorization` | one user reads another's object; needs two configured users |

- `positive_data_acceptance` accepts 2xx, 3xx, 401, 403, 404, 409, 429 and
  5xx; `missing_required_header` accepts 400, 401, 403, 406, 415 and 422 (401
  only for `Authorization`). Neither list has 412 or 428; that of
  `negative_data_rejection` has 428. Each is changed with
  `expected-statuses`. [source: st-config] [source: st-checks]

### What it found, and what it reported wrongly

- **Planted violations are found.** A `JSONResponse` built by hand without a
  required field failed `response_schema_conformance` ("size" is a required
  property), and an undeclared 410 failed `status_code_conformance`.
  [observed: scratch run, one plant at a time]
- The same missing field returned through the response model surfaced as
  FastAPI's `ResponseValidationError`, not as a schema failure.
  [observed: scratch run]
- **A real gap.** A JSON body that is not decodable text got a 400 the
  description did not declare: FastAPI turns a `JSONDecodeError` into a 422 and
  other parsing failures into a 400. [observed: scratch run, body of five null
  bytes] [source: fa-routing]
- **Undeclared error shapes are found.** With the problem responses not
  declared, all five operations failed, on the undeclared 404 or on
  `application/problem+json` where the description still said
  `application/json`. [observed: scratch run]
- **A `default` answer hides an undeclared status.** The notebook gives every
  operation one ([Errors](../errors.md)), so `status_code_conformance` passes
  any status. A check of the project's own asks for the number.
  [source: st-checks] [observed: a planted 418]
  [pins: tests/api/test_generated_requests.py::test_a_status_the_operation_does_not_list_is_found]
- **An unknown position: false positive, both ways.** A 410 for a position
  that fits its pattern failed `positive_data_acceptance`. One for a request
  with another mistake failed `negative_data_rejection`, since the server
  reads the position first. [observed: the notebook's run, without the
  exclusion]
- **A rule stated in words only: false positive.** `after` together with
  `cursor` is a 422, which failed `positive_data_acceptance`. [observed: the
  same]
- **`\S` has two meanings.** JSON Schema's patterns are ECMA-262's, where
  U+FEFF is white space and U+0085 is not; in Pydantic's Rust regex it is the
  other way round. So a title of only U+0085 fits the description and got a
  422, in one of three runs of 1500 examples per operation. [observed: seeds
  1, 2 and 3, on Hypothesis 6.177.4; Node and `jsonschema-rs` agree with each
  other]
- **`$` before a last line feed: no problem here.** `jsonschema-rs` and the
  server both refuse `"a\n"` for `^[^\r\n]*$`. [observed: 24 December 2026]
- **Opaque cursor: false positive.** The description can only call a cursor a
  string, so a made-up one refused with 422 failed `positive_data_acceptance`.
  [observed: scratch run]
- **Stale `If-Match`: false positive.** A 412 failed
  `positive_data_acceptance` as soon as a test reached an existing item.
  [observed: scratch application, stateful]
- **428: false positive.** With `If-Match` declared required and the handler
  answering 428 without it, `missing_required_header` failed ("Got 428 ...
  expected 400, 401, 403, 406, 415, 422"). With the header not declared, the
  428 failed `positive_data_acceptance`. [observed: scratch application, item id
  set for every case in a `before_call` hook]
- **Pydantic's defaults: reported as failures.** `{"size": false}` for an
  `int` was accepted and failed `negative_data_rejection`, with and without
  `extra="forbid"`. [observed: two routes with non-strict models] The docs name
  strict models, `extra="forbid"`, `generation.allow-extra-parameters = false`
  or disabling the check as the ways out. [source: st-python-apps]
- **Pydantic's dates: the same, and a real mistake.** `{"date": 0}` for a
  `date` in a request's body was accepted as 1 January 1970. [observed: 25
  December 2026, the notebook's own route that starts a session, Pydantic
  2.14] Pydantic takes a number or a text of digits as the time since 1970,
  and a moment at midnight as its date. [observed: the same version,
  `TypeAdapter(date)`] In strict mode it refuses the text `2026-12-23` too
  unless it reads the JSON itself. [observed: the same]

### This server's middleware

- With `X-Requested-With` on every call, all four real operations passed.
  Without it, `POST /api/logout` failed on an undeclared 403, and every
  operation failed `unsupported_method`: the forgery defence answers 403
  before routing can answer 405. [observed: real application] The check lets
  a 401 or 403 pass on an operation that declares security. [source:
  st-checks-src] (`unsupported_method`)
- Under the notebook's own login and without a login session, every operation
  but `/api/health` failed on an undeclared 401. [observed:
  `create_app(WITHOUT_A_LOGIN_SESSION)`]
- The real description declares no security, so `ignored_auth` had nothing to
  test. With a cookie scheme declared for the whole document it failed all
  three GET operations: a login under a fixed name names every request without a cookie, and
  `/api/health` is open on purpose. [observed: real application with the
  scheme added to `app.openapi()`]
- Under a login without a logout, logging out always answers its declared 404, so the generated
  test passes without ever reaching the 204. [observed: real application]
- Headers for every call: `headers` in the configuration or the argument of
  `call_and_validate`. [source: st-config] [observed: the argument] Login:
  `@schema.auth()` or `[auth]` settings, including a login whose cookie is
  sent back. [source: st-python-apps] [source: st-auth]

### Reaching a success answer

- Generated ids do not exist. In the scratch run GET, PATCH and DELETE on
  `/api/items/{item_id}` answered 404 or 422 about 110 to 145 times each and
  **never 2xx**, and the tests passed. [observed: count of answers by
  operation and status]
- `st run` printed warnings for this ("Missing test data", "Schema validation
  mismatch") and exited with 0; `[warnings] fail-on` makes them fail the
  command. The pytest runs printed none. [observed: both] [source: st-config]
- A `map_path_parameters` hook that returns a known id gave GET and DELETE 100
  successes each; it acts in the fuzzing and stateful phases, not in the
  coverage phase. [observed: scratch run, with a global `before_call` hook
  putting the item back before every call] [source: st-extending]
- A dictionary of known values, bound to a parameter or a field of the body
  (`"path.campaign_id"`, `"body.list_id"`) with a probability, acts in the
  fuzzing phase; the coverage phase takes its first valid entry.
  [source: st-dictionaries] In the notebook's run no operation in a campaign
  reached a 2xx without them; with them each did, from 19 of 129 requests
  (an entity's history) to 71 of 117 (a campaign). [observed: both]
- A value that stands in a dictionary more than once is drawn more often.
  [observed: the notebook's run]
- A `filter_case` hook on a schema leaves out cases in the coverage and the
  fuzzing phase alike. [source: st-hooks]

### Stateful tests

- `schema.as_state_machine()` chains operations through links it infers from
  names and schemas and through declared OpenAPI links; under pytest it is a
  separate test class. [source: st-stateful] [source: st-stateful-guide]
- Without declared links it created, read and deleted items, but a
  PATCH succeeded in one of 11 runs, once, and a well-formed one for an existing item got 412: nothing told
  it that the `ETag` belongs in `If-Match`. `st run` did the same. With links
  passing `$response.header.ETag`, PATCH succeeded 3 to 43 times in 100 scenarios.
  [observed: scratch application]
- A link must spell the parameter as the description does: FastAPI wrote the
  header as `if-match`, and a link to `If-Match` was an error.
  [observed: scratch application]
- A planted DELETE that kept the item failed `use_after_free` in three of
  three runs. [observed: scratch application, store emptied in `setup`]
- State kept between scenarios makes it flaky: with the store not emptied, 4
  of 5 runs failed with Hypothesis's `FlakyStrategyDefinition`; emptied in the
  state machine's `setup`, 20 of 20 passed, with random or counted ids and
  with or without declared links. [observed: five runs of each,
  412 accepted through `expected-statuses`; without that the 412 fails them]

### Repeatability and time

- Schemathesis sets its own seed per operation, new for each run unless
  configured, so `--hypothesis-seed` and pytest-randomly's seed do not fix the
  generated requests. [source: st-builder-src] [observed: three runs each,
  hash of all requests sent]
- Identical requests on each run came from `seed = 42` or
  `generation.deterministic = true` in the configuration file, or from
  Hypothesis's `ci` profile, which the `CI` variable selects under pytest but
  not for `st run`. [source: st-cicd] [observed: three runs each,
  `-p no:randomly`] With pytest-randomly shuffling and `seed = 42`, two of three runs sent the same set of requests
  and the third a different one. [observed: hash of the sorted requests]
- One cause of such a difference: the methods an address does not declare are
  tried once per address and schema object, by whichever of its operations
  runs first. [source: st-schemas-src] With a schema object per operation
  (`schemathesis.pytest.parametrize(**schemas)`, [source: st-pytest]), five
  shuffled runs, three of them under `CI`, sent the same requests; with one
  for all, runs differed in nothing but that. The header
  `X-Schemathesis-TestCaseId` is new each time. [observed: the notebook's run,
  hash of method, address, body and the other headers]
- The configured seed did not fix the state machine; `--hypothesis-seed` and
  `CI` did, with counted ids; with random ids from the server the requests
  differed under `CI` too. [observed: three runs each; the two seeds also through
  `Flow.TestCase` and `Flow.run`]
- Time per operation: 0.02 s for the real operations, which take no
  parameters; 0.3 to 0.7 s in the scratch run; 0.05 to 0.25 s with 10
  examples. The state machine took 2.2 to 3.1 s for 100 scenarios, 0.2 s for
  10; loading costs about a second per run. [observed: `--durations`]
- With SQLite behind the routes, the notebook's fourteen operations took 12 s
  together, the slowest 1.6 s. [observed: `--durations`, 24 December 2026]
- Lines that only a generated test runs count in the coverage report, though
  the application runs on another thread. [observed: the notebook's run alone
  under `--cov`]
- `max_examples` limits the fuzzing phase and the state machine's scenarios;
  the coverage phase sends a fixed number of boundary cases. [source: st-data]
  [source: st-config]

### Leaving out a check, with a reason

- For one test: `excluded_checks=[...]` or `checks=[...]`. For all, or for
  chosen operations: `checks.<name>.enabled = false` or `expected-statuses` in
  `schemathesis.toml` or `[tool.schemathesis]` of `pyproject.toml`, where a
  TOML comment can hold the reason. [source: st-checks] [source: st-config]
  [source: st-changelog] (4.36.0) [observed: `excluded_checks`, and a
  `schemathesis.toml` in the working directory with one `[[operations]]`
  entry; both silenced the cursor]
- Turning off `unsupported_method` hides the report, not the requests: the
  undeclared methods are still sent until `phases.coverage.unexpected-methods`
  is emptied. [source: st-triage]
- A function under `@schemathesis.check` adds a check on every answer, such as
  "a change carries this header"; it then also ran in the module's other
  tests. [observed: scratch application]

### What generated tests cannot tell

- They compare answers with the description. A rule the description does not
  state (who may write in a campaign, what a write does to other data) is checked
  only by a check written for it; Schemathesis's own comparison gives "Exact
  business assertions on flows you know" to hand-written tests. [source:
  st-comparison]
- They do not judge the description: a route that breaks a convention and
  describes itself correctly passes. This follows from the claim above; the same
  comparison gives "Style and correctness rules for the schema document" to
  linters. [source: st-comparison]

### Alternatives

None found that is maintained, calls an ASGI application in process and
generates requests from the description.

- CATS 16.0.1 (Apache-2.0, December 2026): negative and boundary tests from
  OpenAPI 3.0 or 3.1; a native binary or a Java 25 jar. [source: cats]
- EvoMaster 6.3.0 (LGPL-3.0, December 2026): black-box mode for any language
  against a running server; writes test files, Python among them; OpenAPI 2.0
  to 3.1. [source: evomaster]
- RESTler (MIT, last push June 2026, tag v9.3.1, no GitHub release): stateful fuzzing in
  separate compile, test and fuzz steps. [source: restler]
- Dredd: archived on GitHub, last release November 2021, OpenAPI 3
  "experimental". [source: dredd]
- openapi-core 0.23.1 (BSD-3-Clause, April 2026) validates requests and
  answers a test already makes; it generates none. [source:
  openapi-core-readme] Its `fastapi` extra allows FastAPI below 0.140 and its
  `starlette` extra Starlette below 1.1.0, both older than this repository's.
  [source: openapi-core]

### Linters for the description

| | Spectral 6.17.1 | Redocly CLI 2.98.0 | vacuum 0.43.2 |
| --- | --- | --- | --- |
| Released | 6 November 2026 | 21 December 2026 | 15 December 2026 |
| Licence | Apache-2.0 | MIT | MIT |
| Runs on | Node 22, or 24 and later | Node 22.13 or later, or a binary | a binary; the npm package needs Node 24.16 |
| Custom rules | YAML, JavaScript functions | YAML assertions, JavaScript plugins | Spectral's YAML, JavaScript functions |
| Time, five operations | 0.6 to 0.7 s | 0.2 s | 0.04 s |

- Sources of the table: [source: spectral-npm] [source: spectral-readme]
  [source: redocly-npm] [source: redocly-install] [source: redocly-rules]
  [source: vacuum-npm] [source: vacuum-readme] [observed: the times, and
  vacuum running the Spectral ruleset below unchanged]
- All three read OpenAPI 3.1. [source: spectral-readme] [source:
  redocly-readme] [source: vacuum-readme]
- Redocly CLI sends anonymised usage data unless `REDOCLY_TELEMETRY=off` or
  `telemetry: off` is set. [source: redocly-usage]
- The npm client of Node 26.15.1 blocked the install script that downloads
  vacuum's binary; the README names allowing it, or a prebuilt binary.
  [observed: `npm i @quobix/vacuum`] [source: vacuum-readme]

### The same two conventions, by linter and by pytest

- **"Every 4xx is `application/problem+json`", and "every POST, PUT, PATCH and
  DELETE has an `Idempotency-Key` header parameter".** Spectral, vacuum,
  Redocly CLI (an assertion and a plugin) and a pytest walk over
  `app.openapi()["paths"]` each reported the scratch operations that broke
  them. [observed: exported descriptions of the real and scratch applications]
- Rules can pass by matching nothing. A Spectral rule on an operation's
  `parameters` said nothing about an operation that has none; the rule had to
  start at the operation. Redocly's assertion on the media types missed the
  real logout's 404, which declares no content. [observed: the same runs]
- **"Every operation that is not open declares an error."** A linter needs the
  open paths written into its rule or the description; the pytest walk
  imported `OPEN_PATHS` from `whatshisname.api.login`. [observed: both]
- **"Every route has the membership dependency."** Two routes, one with the
  dependency, had the same parameters in the description, so no linter can
  tell them apart; a walk over each route's `dependant` did.
  [observed: scratch router]
- That walk needs `fastapi.routing.iter_route_contexts(app.routes)`: a loop
  over `app.routes` for `APIRoute` skipped the routes of the included router. A
  route with `include_in_schema=False` is absent from the description but not
  from this walk. [observed: scratch router] See
  [shared checks in FastAPI](fastapi-shared-checks.md).
- Neither sees what middleware answers, such as this server's 401 and 403,
  unless the description declares it; only a request shows it.
  [observed: the middleware runs above]

### Breaking changes between two descriptions

- oasdiff 1.46.0 (Apache-2.0, 16 December 2026) is a single binary and reads
  OpenAPI 3.1. [source: oasdiff-release] [source: oasdiff-31]
- `oasdiff breaking` reports errors and warnings, `changelog` also harmless
  changes; `--fail-on ERR` exits with 1 on an error. [source: oasdiff-breaking]
- Errors: a required response field removed, a new required request field, a
  lowered `maxLength`, an operation removed. Information only: a new optional
  parameter, a removed 412, and a renamed operation id.
  [observed: the scratch description against an edited copy]
- Others: openapi-changes 0.6.0, with configurable breaking rules [source:
  openapi-changes], and Redocly's `diff`, whose rules are marked experimental
  [source: redocly-diff]. Neither was run.

## Where this project departs from the subject

It uses Schemathesis as it is meant to be used, under pytest and in process
([Testing](../testing.md), Tests generated from the API's description). Three
things differ from its defaults:

- each operation gets a schema object of its own, so that shuffled runs send
  the same requests;
- a check of its own asks for the status by number, next to the built-in one;
- for a 410 of the history alone, `positive_data_acceptance` and
  `negative_data_rejection` are left out, and two kinds of request are
  filtered out before they are sent (What it found, above).

No linter, stateful test or oasdiff is used.

## Not covered

- A live `text/event-stream` route under Schemathesis. It stops after 20
  events or the request timeout [source: st-config]; how that ends an endless
  stream in process was not tried.
- `object_level_authorization` with two users, as a check on who may write: a scratch
  application with two logins would settle what it needs.
