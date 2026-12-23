---
type: Reference
title: How FastAPI builds the OpenAPI document
description: How FastAPI forms operation ids, response and component schemas, the 422 response and the document's version and caching, how stable the output is between runs, and what an upgrade can change in it.
subject_version: "FastAPI 0.168.1 with Pydantic 2.14.4; the testing section: FastAPI 0.168.3"
valid_for: "FastAPI 0.168.x with Pydantic 2.x"
generated:
  by: process:researching-references
  at: 2026-12-18T07:14:35+00:00
stale_after: 2027-06-18T07:14:35+00:00
verified:
  - by: process:researching-references
    at: 2026-12-18T07:45:00+00:00
  - by: process:researching-references
    at: 2026-12-22T18:26:00+01:00
status: stable
sources:
  - id: fa-clients
    title: FastAPI docs, Generating SDKs (docs/en/docs/advanced/generate-clients.md at 0.168.1)
    resource: https://raw.githubusercontent.com/fastapi/fastapi/0.168.1/docs/en/docs/advanced/generate-clients.md
    accessed: 2026-12-18
  - id: fa-separate
    title: FastAPI docs, Separate OpenAPI Schemas for Input and Output or Not (docs/en/docs/how-to/separate-openapi-schemas.md at 0.168.1)
    resource: https://raw.githubusercontent.com/fastapi/fastapi/0.168.1/docs/en/docs/how-to/separate-openapi-schemas.md
    accessed: 2026-12-18
  - id: fa-release-notes
    title: FastAPI release notes (docs/en/docs/release-notes.md, at 0.168.1 and on master up to 0.168.3)
    resource: https://raw.githubusercontent.com/fastapi/fastapi/master/docs/en/docs/release-notes.md
    accessed: 2026-12-18
  - id: fa-utils-source
    title: FastAPI 0.168.1 source, fastapi/utils.py (generate_unique_id; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/utils.py
    accessed: 2026-12-18
  - id: fa-routing-source
    title: FastAPI 0.168.1 source, fastapi/routing.py (route set-up, unique_id, response_model; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/routing.py
    accessed: 2026-12-18
  - id: fa-openapi-source
    title: FastAPI 0.168.1 source, fastapi/openapi/utils.py (get_openapi, get_openapi_path, get_openapi_operation_metadata; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/openapi/utils.py
    accessed: 2026-12-18
  - id: fa-app-source
    title: FastAPI 0.168.1 source, fastapi/applications.py (FastAPI.openapi, openapi_version; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/applications.py
    accessed: 2026-12-18
  - id: fa-compat-source
    title: FastAPI 0.168.1 source, fastapi/_compat/v2.py (get_definitions; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/_compat/v2.py
    accessed: 2026-12-18
  - id: fa-deps-source
    title: FastAPI 0.168.1 source, fastapi/dependencies/utils.py (_get_body_field; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.1/fastapi/dependencies/utils.py
    accessed: 2026-12-18
  - id: pydantic-config
    title: Pydantic 2.14.4 source, pydantic/config.py (json_schema_serialization_defaults_required; read in .venv)
    resource: https://github.com/pydantic/pydantic/blob/v2.14.4/pydantic/config.py
    accessed: 2026-12-18
  - id: fa-routing-0168-3
    title: FastAPI 0.168.3 source, fastapi/routing.py (serialize_response, get_request_handler; read in .venv)
    resource: https://github.com/fastapi/fastapi/blob/0.168.3/fastapi/routing.py
    accessed: 2026-12-22
---

# How FastAPI builds the OpenAPI document

How FastAPI turns this project's routes and Pydantic models into the OpenAPI document that `scripts/export_openapi.py` writes and `make api-client` turns into `client/src/lib/api/generated/schema.ts`. How openapi-typescript reads that document is [its own page](openapi-typescript-client.md).

## Scope

- Covers: operation ids, response schemas, `components/schemas` and their names, `separate_input_output_schemas`, the 422 response, the `openapi` version, `app.openapi()` caching, determinism, upgrade drift; what `make contract` and FastAPI's response validation check (added 22 December 2026).
- Does not cover: security, callbacks, webhooks, forms and files, streaming, `responses=` beyond the 422 rule, openapi-typescript.
- Depended on by: `src/whatshisname/api/app.py` (`_operation_id`, `create_app`), `src/whatshisname/api/schemas.py`, `scripts/export_openapi.py`, `Makefile` (`api-client`, `contract`), `.agents/skills/changing-the-api/SKILL.md`.

## Claims

### Operation ids

- FastAPI's default operation id joins the function name, the path and the method so ids are unique; a custom `generate_unique_id_function` takes an `APIRoute` and returns a string, and then uniqueness is the caller's job. [source: fa-clients] (Client Method Names; Custom Generate Unique ID Function)
- The default, `generate_unique_id`, is `f"{route.name}{route.path_format}"` with every non-word character replaced by `_`, then `_` and the lower-cased first method of `route.methods`. [source: fa-utils-source] (`generate_unique_id`) `read_version` at `/api/version` would get `read_version_api_version_get`.
- `route.unique_id` is `route.operation_id` when the route sets `operation_id=`, otherwise the result of the route's, router's or app's `generate_unique_id_function`. [source: fa-routing-source] (route set-up, `route.unique_id = route.operation_id or current_generate_unique_id(route)`) An explicit `operation_id=` therefore beats this project's function. [observed: a scratch app with `operation_id="custom_c"` got `custom_c`]
- `route.name` is the endpoint function's name unless the decorator passes `name=`. [source: fa-routing-source] (`route.name = get_name(endpoint) if name is None else name`) So with this project's `_operation_id`, both renaming the function and passing `name=` change the operation id. [pins: tests/api/test_app.py::test_an_operation_id_is_the_name_of_its_route_function]
- The unique id also names generated models: a route with more than one body parameter gets a component `Body_<unique id>`, and a response that is not a bare model gets the title `Response <Unique Id>` (`Response_` plus the id, title-cased by Pydantic). [source: fa-clients] (Custom Generate Unique ID Function) [source: fa-deps-source] (`_get_body_field`) [source: fa-routing-source] (`response_name = "Response_" + route.unique_id`) [observed: `take_two(a: A, b: A) -> list[A]` on `create_app()` gave `Body_take_two` and `Response Take Two`]
- The operation's `summary` is `route.name` with `_` replaced by spaces and title-cased (`Read Version`), unless `summary=` is set; its `description` is the endpoint's docstring. [source: fa-openapi-source] (`generate_operation_summary`) [source: fa-routing-source] (`route.description = ... inspect.cleandoc(route.endpoint.__doc__ ...)`)
- The "Duplicate Operation ID {id} for function {name} at {file}" `UserWarning` is raised by `warnings.warn` in `get_openapi_operation_metadata`, while the document is built, not when the route is registered or the app starts; the document is still produced, with the duplicate id. [source: fa-openapi-source] (`get_openapi_operation_metadata`) [pins: tests/api/test_app.py::test_two_routes_with_one_function_name_are_warned_about]
- Outside pytest the warning goes to stderr and the process exits 0, so `python -m scripts.export_openapi` and hence `make contract` do not fail on a duplicate by themselves. [observed: a scratch script adding a second `read_version` to `create_app()` and writing `app.openapi()` exited 0 with the warning on stderr]
- An `api_route` with several methods is one route, so a function that ignores the method gives every method the same id and warns. The default picks `list(route.methods)[0]` from a set, so its id for such a route varied with `PYTHONHASHSEED`. [observed: `api_route("/x", methods=["GET", "POST", "PUT"])` under seeds 1, 2, 3 gave `handle_x_x_get`, then `handle_x_x_post`, on every method]

### Response schemas and components

- With no `response_model=`, the return annotation becomes the response model, unless it is a `Response` subclass (no model) or a stream item type. [source: fa-routing-source] (`if isinstance(response_model, DefaultPlaceholder): return_annotation = get_typed_return_annotation(endpoint)` ...) An explicit `response_model=` wins over the annotation. [observed: `response_model=Comp` on a function annotated `-> dict` documented `Comp`]
- The success response is keyed by the route's `status_code`, else the default of the response class's `status_code` parameter (200 for `JSONResponse`), and gets the description `Successful Response`; a status that allows no body (204, 304) gets no `content`. [source: fa-openapi-source] (`get_openapi_path`, `is_body_allowed_for_status_code`) [observed: `status_code=201` gave key `201`; `-> None` at 200 gave `content` with an empty schema; `status_code=204` gave no `content`]
- Each Pydantic model reached from a route becomes a component under `components/schemas`, named after the class; the model's docstring becomes its `description` (cut at the first `\f`) and each field gets a `title` from its name. [source: fa-compat-source] (`get_definitions`) [observed: the exported document at d7305b7, `VersionInfo` with `description` from its docstring]
- Two models with the same class name in different modules are both renamed to module-qualified names, e.g. `pkg__m1__Thing` and `pkg__m2__Thing`, so adding a same-named model renames a component that already existed. [observed: two `Thing` classes in a scratch package `pkg.m1`, `pkg.m2`]
- A field with a default is not in `required`; a field without one is. [observed: `Item(name: str, note: str = "")` gave `required: ["name"]`] How openapi-typescript types it: [openapi-typescript-client.md](openapi-typescript-client.md).
- Pydantic marks defaulted fields required in the serialization schema only when the model sets `json_schema_serialization_defaults_required=True`; the default is `False`. [source: pydantic-config] (`json_schema_serialization_defaults_required`)
- FastAPI asks for a validation schema for inputs and a serialization schema for outputs (`separate_input_output_schemas=True`, the default), and a model used both ways appears as `<Name>-Input` and `<Name>-Output` only when the two schemas differ. [source: fa-compat-source] (`get_definitions`) The split appeared for a `computed_field` (in `-Output` only, `readOnly`), a `Decimal` field (input number or string, output string) and a model with `json_schema_serialization_defaults_required=True`; a model with only plain fields and defaults stayed one component. [observed: scratch models on FastAPI 0.168.1 and Pydantic 2.14.4] Why identical schemas collapse to one name is Pydantic's `GenerateJsonSchema.generate_definitions`, not read for this page.
- FastAPI's own page says a field with a default is required in `Item-Output`, giving two schemas for its `description: str | None = None` example. [source: fa-separate] (Model for Output; Model for Input and Output in Docs) That example, run on 0.168.1 with Pydantic 2.14.4, gives one `Item` with `required: ["name"]`. [observed: the page's own model, used as body and as `-> list[Item]`] The page is out of step with the installed versions; trust the observation.
- `separate_input_output_schemas=False` gives one schema per model, in validation mode, except for a model with a computed field, which still splits. [source: fa-separate] (Same Schema for Input and Output Models in Docs) [source: fa-compat-source] (`_has_computed_fields`) [observed: `FastAPI(separate_input_output_schemas=False)` with a computed-field model gave `Comp-Input` and `Comp-Output`]

### The 422 response

- A route gets a `422` "Validation Error" response pointing to `HTTPValidationError` when it has any path, query, header or cookie parameter or a body, unless it already declares `422`, `4XX` or `default`; the first such route also adds the `HTTPValidationError` and `ValidationError` components. [source: fa-openapi-source] (`get_openapi_path`, `http422`) A route with neither gets no 422 and adds neither component. [observed: the exported document at d7305b7 has only `200` and `VersionInfo`]
- `ValidationError` has `loc`, `msg`, `type` (required) and `input`, `ctx` (not required), defined as a literal in FastAPI, not from a model. [source: fa-openapi-source] (`validation_error_definition`)

### Version string and caching

- The document's `openapi` field is `app.openapi_version`, `"3.1.0"` by default, set only as an attribute after construction. [source: fa-app-source] (`openapi_version`) [observed: the exported document at d7305b7]
- `app.openapi()` stores its result in `app.openapi_schema` and returns that same object on later calls, but rebuilds when the router's routes version changes, i.e. after a route is added. [source: fa-app-source] (`FastAPI.openapi`; the docstring says only "stores the result") [observed: a second call returned the same object; after adding a route the next call returned a new one with the new path]
- `info.title` and `info.version` come from `FastAPI(title=..., version=...)`; this project passes `__version__`, so the document changes with every version bump. [source: fa-app-source] (`FastAPI.openapi`) `schema.ts` carries no `info.version`. [observed: `client/src/lib/api/generated/schema.ts` at d7305b7]
- `scripts/export_openapi.py` writes exactly what `create_app().openapi()` returns. [pins: tests/scripts/test_export_openapi.py::test_render_is_the_description_the_application_serves]

### Determinism

- `paths` follows route registration order, `components/schemas` is sorted by name, and the whole document is passed through FastAPI's `OpenAPI` model and `jsonable_encoder`, which fix the top-level key order. [source: fa-openapi-source] (`get_openapi`: `{k: definitions[k] for k in sorted(definitions)}`)
- The export was byte-identical across hash seeds: the real export under `PYTHONHASHSEED` 1 to 5, and a scratch app on `create_app()` with four more routes, two bodies, nested models, path and query parameters and a 204 under seeds 1 to 8. [observed: `sha256sum` of each output] The one hash-dependent path found is the default id of a multi-method route (above), which this project's `_operation_id` avoids by not reading the method.

### Under a path prefix

- The interactive page and the document's `servers` follow the ASGI root path; how, and how the server sets it, is in [Serving an ASGI application under a path prefix a proxy strips](asgi-root-path.md).

### What an upgrade can change without a change here

- FastAPI 0.128.1 added `input` and `ctx` to the `ValidationError` schema. [source: fa-release-notes] (0.128.1, PR #14791) Changes of this kind reach `schema.ts` once a route has parameters or a body.
- Other OpenAPI fixes in recent releases: computed fields with `separate_input_output_schemas=False` (0.123.10), nested computed fields in response models (0.163.1), nullable form unions (0.161.1), form media types (0.158.1). [source: fa-release-notes] Nothing after 0.168.1 up to 0.168.3 touches OpenAPI output. [source: fa-release-notes] (0.168.2, 0.168.3) This sweep was a keyword search of the notes for "OpenAPI", "operation", "ValidationError", "422" and "separate_input", not a full read.
- Pydantic produces the component schemas, so a Pydantic minor release can change titles, `anyOf` forms, nullable shapes or when `-Input`/`-Output` split, with no FastAPI change. [unverified] Reading Pydantic's changelog for JSON-schema entries between 2.x releases would settle which have.

### Testing the description, and the contract with the client

- `make contract` writes the description with `scripts/export_openapi.py`, generates types from it with the client's locked openapi-typescript into a scratch file, and fails when they differ from the committed `client/src/lib/api/generated/schema.ts`; CI's "Contract (API client)" job runs it, and "CI Success" requires that job. [observed: `Makefile` (`generate-api-schema`, `contract`) and `.github/workflows/ci.yml` (`contract`, `ci-success`), 22 December 2026]
- So it checks one thing: that the committed types are what the server's current description gives. It does not run the server, and it does not compare the client's calls or its tests' doubles with the description. [observed: the same files] What the client's side checks is on [the client's page](openapi-typescript-client.md#testing-the-client-against-the-description).
- A route with a response model cannot answer a body outside it: FastAPI validates the return value against the model and raises `ResponseValidationError`, which reaches the client as a 500. [source: fa-routing-0168-3] (`serialize_response`) [observed: an `async def` route annotated `-> V` returning a dict without one of `V`'s required fields, through `ASGITransport`, on FastAPI 0.168.3: `ResponseValidationError` in the test, and a 500 with `raise_app_exceptions=False`] An answer built by hand as a `Response`, such as the 404 of `/api/logout` under a developer's name, is not checked against anything the description says. [source: fa-routing-0168-3] (`get_request_handler`: a returned `Response` is sent as it is)
- Tests generated from the description, which call every operation and check the answers against it, are #22's to choose (milestone "Storage and the API"); this page names no tool for them.

## Where this project departs from the subject

- Operation ids are `route.name` (`_operation_id` in `src/whatshisname/api/app.py`), not FastAPI's default, so the client's names read `read_version`; uniqueness is kept by tests, not by construction.
- The two error components and the 422 that names them are replaced by the notebook's own (`describe_problems` in `src/whatshisname/api/problems.py`; [Errors](../errors.md)).
- A duplicate id fails the tests only because `pyproject.toml` sets pytest's `filterwarnings = ["error"]` and a test builds the document (`tests/scripts/test_export_openapi.py`); `make contract` alone does not catch it.

## Not covered

- No test pins the `3.1.0` version, the absence of a 422 on parameterless routes, component naming, `-Input`/`-Output` splitting or determinism; they rest on the source and the observations above. A snapshot test of the exported document would pin them all.
- How openapi-typescript maps `required`, `default`, `readOnly` and descriptions: [openapi-typescript-client.md](openapi-typescript-client.md). `schema.ts` at d7305b7 carries summaries, docstrings and field titles as comments, so a docstring edit changes it.
- Forms, files and streaming, none of which the API uses yet. Security schemes are in [shared checks in FastAPI](fastapi-shared-checks.md), and declaring an error's shape with `responses=` in [one format for HTTP API errors](http-api-errors.md).
