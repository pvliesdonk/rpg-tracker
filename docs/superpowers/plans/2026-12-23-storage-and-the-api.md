# Storage and the API: plan

Status: agent-authored, 23 December 2026. Milestone [Storage and the API](https://github.com/pvliesdonk/whatshisname/milestone/16): its sixteen `ready` issues, as one stack (the `stacking-prs` skill). The order follows GitHub's issue dependencies. What each issue asks for and what the owner decided stands on the issue; how it is built, in the [storage design](../specs/2026-12-22-storage-design.md) and the [API design](../specs/2026-12-23-api-design.md). This page only divides the work.

- **Sizes** are an estimate against the `shipping-prs` skill's limits. A section that turns out bigger is split before it is coded, and this page changes with it.
- **One subagent builds each pull request** and answers its hosted review. The next one starts when it is settled.
- **A section is marked done in the pull request above it**, since a commit on a settled branch would restack everything above.
- **Every section ends with the same task**: pass the gates in `AGENTS.md`, run the `self-reviewing` skill against the pull request's base, fix or justify every finding, push, open the pull request as a draft on its base, add it to the stack, and take it through the `shipping-prs` skill, steps 5 and 6, until it is settled.

## 1. build(image): take SQLite 3.55 from uv's managed Python

Branch `build/440-sqlite-from-uv`, base `main`. Closes [#440](https://github.com/pvliesdonk/whatshisname/issues/440). Done: [#457](https://github.com/pvliesdonk/whatshisname/pull/457).

`pyproject.toml` (uv's range, in step with `uv_build`), `Dockerfile` (`debian:trixie-slim`, managed Python), `renovate.json5`, `Makefile` (`image-check`), CI where it installs Python. A check of the SQLite version in the tests (developer, CI) and in the image check. Observed on 23 December 2026: uv 0.14.0's Python 3.15.3 carries 3.55.0.

## 2. refactor(server): let the caller hand the application its login

Branch `refactor/442-login-from-outside`, base `build/440-sqlite-from-uv`. Refs [#442](https://github.com/pvliesdonk/whatshisname/issues/442). Done: [#458](https://github.com/pvliesdonk/whatshisname/pull/458).

`create_app` takes any login that can put itself in front of the application, instead of knowing the two there are. No behaviour changes.

## 3. refactor(dev): start a developer's server from a script

Branch `refactor/442-developer-script`, base `refactor/442-login-from-outside`. Refs [#442](https://github.com/pvliesdonk/whatshisname/issues/442). Done: [#460](https://github.com/pvliesdonk/whatshisname/pull/460).

`scripts/developer_server.py`, outside the package and the image, starts the server under a fixed name on 127.0.0.1 only, through `whatshisname.api.serve.serve`, which the `whatshisname` command shares. `make serve-api` and the browser tests run it; `scripts/export_openapi.py` needs no name. The package keeps its developer's login until the next section.

## 4. refactor(server)!: remove the login without a check from the package

Branch `refactor/442-no-login-without-check`, base `refactor/442-developer-script`. Closes [#442](https://github.com/pvliesdonk/whatshisname/issues/442). Done: [#461](https://github.com/pvliesdonk/whatshisname/pull/461).

- From `src/`: `DevLogin`, `FixedNameBackend`, `load_dev_login` and `WHATSHISNAME_DEV_USER` (`login.py`), `is_loopback` and `check_listening_address` (`serve.py`), the conflict with it (`oidc.py`). The logout route's docstring in `app.py` names the fixed name and is part of the API's description, so `make api-client` runs too.
- `make image-check`: the page behind the login, asked in process, needs a login of the check's own, since the image holds no `scripts/`; the start with a fixed name that must be refused goes.
- Tests: `AS_DEVELOPER` and `test_forgery.py` build a `DevLogin`; `test_serve.py` and `test_serve_process.py` start the command with the setting; `test_login_settings.py` and one test in `test_oidc_settings.py` go with what they test.
- `login.md`, threats T3 and T13, `architecture.md`, `README.md` (what the image refuses), and the `writing-tests` skill's row for `AS_DEVELOPER`.
- Size: five source files (`login.py`, `serve.py`, `oidc.py`, `app.py`, `Makefile`), at the limit.

## 5. feat(api)!: answer the framework's errors as problems

Branch `feat/441-problems`, base `refactor/442-no-login-without-check`. Refs [#441](https://github.com/pvliesdonk/whatshisname/issues/441).

RFC 9457 for 404, 405, 422 and 500 under `/api`; none repeats what was sent; an unknown address under `/api` is a 404 for a navigation too. The page of error types, `docs/design/errors.md`.

## 6. feat(api)!: answer every refusal of the login as a problem

Branch `feat/441-refusals`, base `feat/441-problems`. Closes [#441](https://github.com/pvliesdonk/whatshisname/issues/441).

Not logged in, forged request, no logout; described on every route that can give them. The client tells an ended login by its type. The check that walks every route's errors.

What section 5 left ready, and found:

- A refusal is a subclass of `Problem` (`schemas.py`) that fixes its `type`, answered with `problem_response` (`problems.py`), which needs no request and so works from a middleware. Each type gets a heading under Types in `docs/design/errors.md`, and its address joins the test that holds them.
- `describe_problems` gives every operation a `default` problem whose `type` is only `about:blank`, so that a client can tell the listed types apart. An error with a type of its own must therefore be listed by its status: 401 on every operation behind the login, 403 on every one that may change something, and the logout's 404, which `create_app` declares without a body today.
- The no-logout answer gets a type of its own or `about:blank`: the design's table of types does not list it.
- The failure pages of `/api/login` and `/api/login/callback` stay pages; `errors.md` says why.
- Pages that name today's shape: `login.md` (What is refused, Forged requests, Logging out), `errors.md` (Not yet a problem), `http-api-errors.md` (Where this project departs).

## 7. feat(storage): open the database in one place

Branch `feat/443-engines`, base `feat/441-refusals`. Refs [#443](https://github.com/pvliesdonk/whatshisname/issues/443).

SQLAlchemy Core: the engine factory, a read and a write engine, every pragma pinned by a test, the refusals of an old SQLite and of foreign keys that are off.

## 8. feat(storage): make the database from its first revision

Branch `feat/443-first-revision`, base `feat/443-engines`. Refs [#443](https://github.com/pvliesdonk/whatshisname/issues/443).

Alembic as the storage design's section 7 sets it up; the first revision; a revision that fails leaves nothing behind; `alembic check`.

## 9. feat(server)!: keep the database in a folder the operator names

Branch `feat/443-data-folder`, base `feat/443-first-revision`. Closes [#443](https://github.com/pvliesdonk/whatshisname/issues/443).

The required setting and the four start-up cases; `compose.yaml`, README, the image check, the browser tests, the threat model.

## 10. feat(server): back up the database with one command

Branch `feat/444-backup`, base `feat/443-data-folder`. Closes [#444](https://github.com/pvliesdonk/whatshisname/issues/444).

One step of the online backup API into `backups`, dated; never deletes one.

## 11. feat(server): bring the database up to date at a start

Branch `feat/445-upgrade`, base `feat/444-backup`. Closes [#445](https://github.com/pvliesdonk/whatshisname/issues/445).

A backup first; a failure leaves the database as it was and stops the start; a database from a newer server is refused. Tested with a revision made for the test.

## 12. feat(storage): record every write as a change

Branch `feat/446-write-path`, base `feat/445-upgrade`. Refs [#446](https://github.com/pvliesdonk/whatshisname/issues/446).

`change`, `user` and `user_version`; the one write path; the check that a table and its versions have the same columns.

## 13. feat(login): record a user's first login

Branch `feat/446-first-login`, base `feat/446-write-path`. Closes [#446](https://github.com/pvliesdonk/whatshisname/issues/446).

The login makes the user, as a change in the notebook's own history; the developer's script brings an issuer and a subject of its own. Threat model.

## 14. feat(storage): write a new generation after a stop that was not clean

Branch `feat/447-generation`, base `feat/446-first-login`. Closes [#447](https://github.com/pvliesdonk/whatshisname/issues/447).

`generation` and the running marker, written with `synchronous = FULL`; the observation that this makes earlier commits durable, in a reference page.

## 15. feat(login): keep login sessions in the database

Branch `feat/279-login-sessions`, base `feat/447-generation`. Closes [#279](https://github.com/pvliesdonk/whatshisname/issues/279).

`login_session` with a hash of the id; not every request writes the last use. `login.md`, threat model.

## 16. feat(server): put a backup back with one command

Branch `feat/448-restore`, base `feat/279-login-sessions`. Closes [#448](https://github.com/pvliesdonk/whatshisname/issues/448).

Refuses while the server runs, removes `-wal` and `-shm`, keeps the replaced database, writes a new generation, ends every login session.

## 17. feat(storage): make the campaign and its lists at the first start

Branch `feat/449-campaign`, base `feat/448-restore`. Refs [#449](https://github.com/pvliesdonk/whatshisname/issues/449).

`campaign`, `list` and their versions; the setting for the name.

## 18. feat(api): serve the campaign and its lists

Branch `feat/449-campaign-api`, base `feat/449-campaign`. Closes [#449](https://github.com/pvliesdonk/whatshisname/issues/449).

The envelope and the position; the checks of the API design's section 11 that apply to reads.

## 19. feat(server): fill the roster from a temporary file

Branch `feat/450-roster-file`, base `feat/449-campaign-api`. Refs [#450](https://github.com/pvliesdonk/whatshisname/issues/450).

`member` and its versions; the setting whose name says temporary; the removal issue, blocked by #9; the developer's script passes a file of its own. Threat model.

## 20. feat(api): serve the campaign's roster

Branch `feat/450-roster-api`, base `feat/450-roster-file`. Closes [#450](https://github.com/pvliesdonk/whatshisname/issues/450).

The members, as a collection.

## 21. feat(storage): add an entity once, however often the save arrives

Branch `feat/451-entity`, base `feat/450-roster-api`. Refs [#451](https://github.com/pvliesdonk/whatshisname/issues/451).

`entity` and its versions; `request_id` and its fingerprint in the write path.

## 22. feat(api): add an entity and read the campaign's entities

Branch `feat/451-entity-api`, base `feat/451-entity`. Closes [#451](https://github.com/pvliesdonk/whatshisname/issues/451).

The member check in one place; the checks of section 11 that apply to writes.

## 23. feat(api): correct an entity's title or summary

Branch `feat/452-correct-entity`, base `feat/451-entity-api`. Closes [#452](https://github.com/pvliesdonk/whatshisname/issues/452).

`based_on`, refused per field; a repeat succeeds quietly.

## 24. feat(api): read the campaign's history

Branch `feat/453-history`, base `feat/452-correct-entity`. Closes [#453](https://github.com/pvliesdonk/whatshisname/issues/453).

The changes of a campaign and of an entity in pages, and what came after a position; an unknown position is 410.

## 25. test(api): generate requests from the API's description

Branch `test/22-generated-requests`, base `feat/453-history`. Closes [#22](https://github.com/pvliesdonk/whatshisname/issues/22).

Schemathesis, in process, with a fixed seed and known data; each adjusted check has its reason beside it.
