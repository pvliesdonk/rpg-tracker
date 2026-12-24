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

Branch `feat/441-problems`, base `refactor/442-no-login-without-check`. Refs [#441](https://github.com/pvliesdonk/whatshisname/issues/441). Done: [#462](https://github.com/pvliesdonk/whatshisname/pull/462).

RFC 9457 for 404, 405, 422 and 500 under `/api`; none repeats what was sent; an unknown address under `/api` is a 404 for a navigation too. The page of error types, `docs/design/errors.md`.

## 6. feat(api)!: answer every refusal of the login as a problem

Branch `feat/441-refusals`, base `feat/441-problems`. Refs [#441](https://github.com/pvliesdonk/whatshisname/issues/441). Done: [#463](https://github.com/pvliesdonk/whatshisname/pull/463).

Not logged in, forged request, no logout; described on every route that can give them. The check that walks every route's errors, and the `/api` prefix check on the same walk. Five source files, at the limit, so the client follows in the next section; its page keeps working, since the statuses stay.

## 7. feat(client): tell an ended login by its type

Branch `feat/441-ended-login`, base `feat/441-refusals`. Closes [#441](https://github.com/pvliesdonk/whatshisname/issues/441). Done: [#464](https://github.com/pvliesdonk/whatshisname/pull/464).

`client/src/lib/api/client.ts` takes a login for ended when the answer's `type` is `not-logged-in`, not on 401 alone. What section 6 left ready, and found:

- The type is in `schema.ts` as the constant of `NotLoggedIn`, listed as the 401 of every operation behind the login. An open one, `/api/health`, lists none.
- A 401 from something else, such as a proxy in front, is today shown as an ended login, with a link to log in again. Authelia in front answers one to a request that asks for JSON ([reference](../../design/reference/authelia.md)). The issue settles what the page says then: it "still tells an ended login from other failures", so this is one of those, an error status with the text the page already has.
- Tests and browser tests answer a bare 401 in many places (`client.test.ts`, `page.test.ts`, `page.svelte.test.ts`, `layout.svelte.test.ts`, `e2e/page.spec.ts`, `e2e/quality-floor.spec.ts`). Change them through one helper that answers as the server does; do not loosen the check.
- The page reads the logout's 404 by its status, which stays: that problem has no type of its own.
- Pages that say "by its 401": `login.md` (Telling the client, What is refused, Without a login session), `architecture.md`, `threat-model.md` (its rule on redirects).

## 8. feat(storage): open the database in one place

Branch `feat/443-engines`, base `feat/441-ended-login`. Refs [#443](https://github.com/pvliesdonk/whatshisname/issues/443). Done: [#465](https://github.com/pvliesdonk/whatshisname/pull/465).

SQLAlchemy Core: the engine factory, a read and a write engine, every pragma pinned by a test, the refusals of an old SQLite and of foreign keys that are off.

## 9. feat(storage): make the database from its first revision

Branch `feat/443-first-revision`, base `feat/443-engines`. Refs [#443](https://github.com/pvliesdonk/whatshisname/issues/443). Done: [#466](https://github.com/pvliesdonk/whatshisname/pull/466).

Alembic as the storage design's section 7 sets it up; the first revision; a revision that fails leaves nothing behind; the whole of it from the installed package. Five source files, at the limit, so what holds the declared tables follows in the next section.

## 10. feat(storage): hold the declared tables to the rules and the database

Branch `feat/443-declared-tables`, base `feat/443-first-revision`. Refs [#443](https://github.com/pvliesdonk/whatshisname/issues/443). Done: [#467](https://github.com/pvliesdonk/whatshisname/pull/467).

`METADATA` in `whatshisname.storage.tables`, on which every table is declared, with the naming convention; the revisions get it too, so that what they make is named alike. Two checks: every declared table is held to the rules (STRICT, and every constraint named), and the database the revisions make is compared with the declared tables, by the comparison behind `alembic check` and by what that does not see. There is no table yet, so each check is also shown to pass and to fail on tables made for the test.

## 11. feat(storage): tell a first start from a database that has gone

Branch `feat/443-first-start`, base `feat/443-declared-tables`. Refs [#443](https://github.com/pvliesdonk/whatshisname/issues/443). Done: [#468](https://github.com/pvliesdonk/whatshisname/pull/468).

`open_data_folder` in `whatshisname.storage.data_folder`: the four start-up cases the owner agreed, and a refusal that says what to do for a folder the server cannot write to. The first database is made under another name and renamed into place, so that a server killed while making it leaves nothing that looks like one. `open_database` refuses when WAL does not take. #443 is nine source files, so the server and the operator's side follow in the next two sections.

## 12. feat(server): keep a database open while the server runs

Branch `feat/443-server-database`, base `feat/443-first-start`. Refs [#443](https://github.com/pvliesdonk/whatshisname/issues/443). Done: [#469](https://github.com/pvliesdonk/whatshisname/pull/469).

`serve` opens the folder it is given before uvicorn starts, so that a refusal ends the start with a message; the application's lifespan closes it, since a stop by SIGTERM runs nothing after `uvicorn.run`. That lifespan is also where #447 clears its marker. The developer's script gives a folder of its own that git ignores; the browser tests, a fresh one for each server and run. The `whatshisname` command gives the one `WHATSHISNAME_DATA_DIR` names and runs without a database when it is unset, as the image does until the next section. An application can always be built without a database, for the export of the description and for tests. The threat model gains the database.

## 13. feat(server)!: keep the database in a folder the operator names

Branch `feat/443-data-folder`, base `feat/443-server-database`. Closes [#443](https://github.com/pvliesdonk/whatshisname/issues/443). Done: [#470](https://github.com/pvliesdonk/whatshisname/pull/470).

`WHATSHISNAME_DATA_DIR` becomes required: the `whatshisname` command refuses to start without it, and `serve` no longer takes `None`. The tests of the command set it already. The README also says that a network share may claim the write-ahead log SQLite needs without supporting it. `compose.yaml` with `create_host_path: false`, the README with what an operator does before updating, and the image check: a first start, a second one that finds the database, and a missing folder refused.

## 14. feat(server): back up the database with one command

Branch `feat/444-backup`, base `feat/443-data-folder`. Closes [#444](https://github.com/pvliesdonk/whatshisname/issues/444). Done: [#471](https://github.com/pvliesdonk/whatshisname/pull/471).

One step of the online backup API into `backups`, dated; never deletes one. The README's section The data folder is the place for how to make one and where it is.

## 15. feat(server): refuse a database a newer server has changed

Branch `feat/445-newer-database`, base `feat/444-backup`. Refs [#445](https://github.com/pvliesdonk/whatshisname/issues/445). Done: [#472](https://github.com/pvliesdonk/whatshisname/pull/472).

Recognised by a revision this server does not know, before anything is written. With the upgrade it would be six source files.

## 16. feat(server): bring the database up to date at a start

Branch `feat/445-upgrade`, base `feat/445-newer-database`. Closes [#445](https://github.com/pvliesdonk/whatshisname/issues/445). Done: [#473](https://github.com/pvliesdonk/whatshisname/pull/473).

A backup first; a failure leaves the database as it was and stops the start. Tested with a revision made for the test.

- **All revisions that are due become one database transaction**, so that "as it was" holds for the whole upgrade: `transactional_ddl=True` in `migrations/env.py`. Tried on SQLite 3.55.0 with Alembic 1.20.1 and the notebook's own engine: one `BEGIN IMMEDIATE` and one `COMMIT` around two revisions, and when the second raised or orphaned a row, the file was byte for byte as before. `test_a_failure_keeps_the_revisions_before_it` and what `storage.md` says of a failure then turn round.
- **A start that keeps failing must not fill the disk.** Compose's `restart` starts the server again and again, and each start would make a backup that nothing deletes. So a start uses the newest backup made before an upgrade again when it still equals the database byte for byte, apart from the header fields the switch to a rollback journal changes.
- The log has to reach the operator: `open_data_folder` runs before uvicorn sets up logging, and Python drops what is below a warning until then.

`open_data_folder` takes another folder of revisions for a test (`tests/support/revisions.py` writes one).

## 17. feat(storage): record every write as a change

Branch `feat/446-write-path`, base `feat/445-upgrade`. Refs [#446](https://github.com/pvliesdonk/whatshisname/issues/446). Done: [#474](https://github.com/pvliesdonk/whatshisname/pull/474).

`change`, `user` and `user_version`; the one write path; the check that a table and its versions have the same columns.

That check is one more rule in `RULES` (`tests/storage/table_checks.py`): a function that takes a declared table and says what is wrong with it. A table's `metadata` leads to its versions table.

## 18. feat(login): record a user's first login

Branch `feat/446-first-login`, base `feat/446-write-path`. Closes [#446](https://github.com/pvliesdonk/whatshisname/issues/446). Done: [#475](https://github.com/pvliesdonk/whatshisname/pull/475).

The login makes the user, as a change in the notebook's own history; the developer's script brings an issuer and a subject of its own. Threat model.

## 19. feat(storage): write a new generation after a stop that was not clean

Branch `feat/447-generation`, base `feat/446-first-login`. Closes [#447](https://github.com/pvliesdonk/whatshisname/issues/447). Done: [#477](https://github.com/pvliesdonk/whatshisname/pull/477).

`generation` and the running marker, written with `synchronous = FULL`; the observation that this makes earlier commits durable, in a reference page.

## 20a. fix(storage): keep stored values out of the log

Branch `fix/279-values-out-of-the-log`, base `feat/447-generation`. Refs [#279](https://github.com/pvliesdonk/whatshisname/issues/279). Done: [#478](https://github.com/pvliesdonk/whatshisname/pull/478).

`hide_parameters` on every engine, before the login writes names and hashes too.

Section 20 was one pull request until it was sized: it would have changed seven source files, since the queries belong in `whatshisname.storage`.

## 20b. feat(storage): keep login sessions in a table

Branch `feat/279-login-session-table`, base `fix/279-values-out-of-the-log`. Refs [#279](https://github.com/pvliesdonk/whatshisname/issues/279). Done: [#479](https://github.com/pvliesdonk/whatshisname/pull/479).

`login_session` with a hash of the id, written through the writer: with it comes the exception to `refuse_unrecorded_writes`, which section 19 did not need, since the generation has an engine of its own. What begins, finds and ends a login session, on a clock that survives a restart; not every request writes the last use. Nothing uses the table yet.

## 20c. feat(login): keep login sessions in the database

Branch `feat/279-login-sessions`, base `feat/279-login-session-table`. Closes [#279](https://github.com/pvliesdonk/whatshisname/issues/279). Done: [#481](https://github.com/pvliesdonk/whatshisname/pull/481).

The login uses them, off the event loop; what a user sees when the database fails. `README.md`, `login.md`, threat model.

## 21a. feat(server): refuse a second server on one data folder

Branch `feat/448-folder-lock`, base `feat/279-login-sessions`. Refs [#448](https://github.com/pvliesdonk/whatshisname/issues/448). Done: [#482](https://github.com/pvliesdonk/whatshisname/pull/482).

A lock (`flock`) on the data folder itself, for as long as the server runs. It holds between containers and between a container and its host, and leaves no file ([reference](../../design/reference/container-data-folder.md), A lock on the folder).

Section 21 was one pull request until it was sized: the lock is a behaviour of its own, and the restore rests on it.

## 21b. feat(server): put a backup back with one command

Branch `feat/448-restore`, base `feat/448-folder-lock`. Closes [#448](https://github.com/pvliesdonk/whatshisname/issues/448). Done: [#483](https://github.com/pvliesdonk/whatshisname/pull/483).

Refuses while the server runs, has SQLite empty and remove `-wal` and `-shm`, keeps the replaced database, writes a new generation, ends every login session.

What it can rely on from section 19: a backup of a running server's database carries the marker, so the start after it writes a new generation by itself; a backup of a stopped server's, or one made before an upgrade, may not. So the restore writes one itself, whatever the marker says, through `open_for_the_disk`. A backup from before revision 0003 has no `generation` table: the start's upgrade makes it, with a new value. The marker cannot tell a running server from one that was killed.

What it can rely on from section 20b: the writer lets a plain `DELETE FROM login_session` through, which ends every login session. A backup from before revision 0004 has no such table.

What it can rely on from section 21a: `FolderLock.take` fails at once while a server runs on the folder. `whatshisname backup` does not take that lock, so the restore has to keep a backup off by the lock on `backups`.

## 22a. feat(storage): keep a campaign and its lists

Branch `feat/449-campaign`, base `feat/448-restore`. Refs [#449](https://github.com/pvliesdonk/whatshisname/issues/449). Done: [#484](https://github.com/pvliesdonk/whatshisname/pull/484).

`campaign`, `list` and their versions; what makes the first campaign with its five lists, as one change of the notebook's own; the check that a campaign's table names the campaign in every key. Nothing makes a campaign yet.

Section 22 was one pull request until it was sized: with the setting and all that starts a server it would have changed seven source files.

## 22b. feat(server): make the campaign and its lists at the first start

Branch `feat/449-first-start`, base `feat/449-campaign`. Refs [#449](https://github.com/pvliesdonk/whatshisname/issues/449). Done: [#485](https://github.com/pvliesdonk/whatshisname/pull/485).

The setting for the name, without which a start that finds no campaign is refused; the developer's script, `compose.yaml` and the image check bring one. Whoever runs the `edge` image has to set it before updating.

## 23a. feat(api)!: refuse a query parameter the API does not know

Branch `feat/449-query-parameters`, base `feat/449-first-start`. Refs [#449](https://github.com/pvliesdonk/whatshisname/issues/449). Done: [#486](https://github.com/pvliesdonk/whatshisname/pull/486).

One dependency on one router that every route of the API hangs on, the present ones included; apart from the campaign, because it changes what those answer. `tests/api/test_route_errors.py` asks every route.

Later sections: a route on that router (`_api_router`) needs nothing for it. A parameter counts as known once the description names it, a dependency's included.

## 23b. feat(api): serve the campaign and its lists

Branch `feat/449-campaign-api`, base `feat/449-query-parameters`. Closes [#449](https://github.com/pvliesdonk/whatshisname/issues/449). Done: [#487](https://github.com/pvliesdonk/whatshisname/pull/487).

The envelope and the position; the checks of the API design's section 11 that apply to reads.

Later sections can rely on this ([API](../../design/api.md), A route that reads):

- **A read**: a `def` route that takes `DatabaseDep`, reads in one `read_notebook` block and returns `answer(reading.position, data)`. The walks in `tests/api/test_conventions.py` and `test_route_errors.py` then cover it without a change. Its queries are functions in storage that take the connection.
- **A route in a campaign** hangs on `campaign_router`, takes `CampaignId`, and calls `existing_campaign` first. The member check of section 27 becomes a dependency of that router.
- **In a test**, `notebook` is a database with the first campaign and `notebook_client` a client of an application with it (`tests/api/conftest.py`); both make the test medium.
- **A position is only written so far**, by `position_text`. Section 28 is the first to read one back, for `based_on`, and puts that beside it. A text that is no position is best treated as an unknown one, as a position of another generation or with a number above the latest is: an update of the server may change the form.

## 24a. feat(storage): keep a campaign's members

Branch `feat/450-roster-storage`, base `feat/449-campaign-api`. Refs [#450](https://github.com/pvliesdonk/whatshisname/issues/450). Done: [#489](https://github.com/pvliesdonk/whatshisname/pull/489).

`member` and its versions; what reads the temporary file and brings the roster in step with it, in a module of its own that nothing calls yet; the issue for removing that, [#488](https://github.com/pvliesdonk/whatshisname/issues/488), blocked by #9.

Section 24 was one pull request until it was sized: with the setting, the developer's script and `compose.yaml` it would have changed seven source files.

## 24b. feat(server): fill the roster from a temporary file

Branch `feat/450-roster-file`, base `feat/450-roster-storage`. Refs [#450](https://github.com/pvliesdonk/whatshisname/issues/450). Done: [#490](https://github.com/pvliesdonk/whatshisname/pull/490).

The setting whose name says temporary; the developer's script passes a file of its own; `compose.yaml`, the README and the threat model.

`NotebookSettings` in `api/serve.py` is what a start is told of the notebook itself; what the file says joins it. The roster is filled after `create_app` and before uvicorn runs: the campaign is there then, and so is the user of a developer's run, whom its login records as it is put in front.

## 25. feat(api): serve the campaign's roster

Branch `feat/450-roster-api`, base `feat/450-roster-file`. Closes [#450](https://github.com/pvliesdonk/whatshisname/issues/450). Done: [#491](https://github.com/pvliesdonk/whatshisname/pull/491).

The members, as a collection.

What the parts below can rely on:

- `whatshisname.storage.members` has what reads members. `find_members(connection, campaign_id)` gives all of them, the archived ones too. The member check (section 27) needs one member by campaign and user: put that function there, not in `temporary_roster.py`, which goes (#488).
- A user has at most one member in a campaign; the table refuses a second. `UNIQUE (campaign_id, id)` is there for a foreign key that keeps what points at a member in that member's campaign.
- Whether an archived member may write is in neither the ontology nor the API design. The roster file leaves an archived member archived. Section 27 asks before it chooses.
- `make serve-api` has a user who is a member (`dev`). `create_app` alone, as most API tests use it, makes none: a test of a write adds one. The browser tests' user (`browser-test`) has none; when one of them writes, add an entry to `scripts/developer_roster.toml`.
- `made_by.name` (section 29) is the member's `name`, found by `user_id`.

## 26. feat(storage): add an entity once, however often the save arrives

Branch `feat/451-entity`, base `feat/450-roster-api`. Refs [#451](https://github.com/pvliesdonk/whatshisname/issues/451). Done: [#492](https://github.com/pvliesdonk/whatshisname/pull/492).

`entity` and its versions; `request_id` and its fingerprint in the write path. This section also adds the two columns to `change`, as its last, with the partial unique index. The first campaign is a change too, so the revision that adds them joins `Revisions.add_campaigns` (`tests/support/revisions.py`), whose database a test starts the server on.

What the sections above can rely on:

- `record_change(..., request=SentRequest(request_id, fingerprint))` raises before its block runs when the request was saved before: `RequestAlreadySavedError`, or `RequestIdReusedError` for another request with the same value. Both have the `number` of the earlier change. A write that changes what exists passes no request.
- `add_entity` gives the entity and whether it was there already. `find_entity_added_by` finds the entity from a change's number, for the answer `request-id-reused`; it fails for a change that touched several entities, which the first write that adds more than one has to settle.
- The fingerprint is any 32 bytes to storage. Section 27c makes it from what the request says, its method, address and checked body in one written form, and not from the bytes received, so that the same request written with other spaces or another order of fields is no other request.
- Whatever reads the history (section 29) names the columns of `change` it wants, never all of them: `request_id` and `request_fingerprint` are not shown.

## 27a. feat(api): let only a member change something in a campaign

Branch `feat/451-member-check`, base `feat/451-entity`. Refs [#451](https://github.com/pvliesdonk/whatshisname/issues/451). Done: [#493](https://github.com/pvliesdonk/whatshisname/pull/493).

Section 27 was one pull request until 24 December 2026, and is three for size: this check, the reads, and the first route that writes.

`require_member`, a dependency of `campaign_router`; the walk that fails for a route that may change something without it; the 403 described as either of two problems. No route of the notebook uses it yet, so the tests ask routes of their own.

What the sections above can rely on:

- A write in a campaign hangs on `campaign_router`, and so refuses a user without a member, and gives the 404 for an unknown campaign, before the route runs.
- An error with a type of its own is raised as `ProblemError` (`whatshisname.api.problems`).

## 27b. feat(api): read the campaign's entities

Branch `feat/451-entity-reads`, base `feat/451-member-check`. Refs [#451](https://github.com/pvliesdonk/whatshisname/issues/451). Done: [#494](https://github.com/pvliesdonk/whatshisname/pull/494).

`GET .../entities`, whole, and `GET .../entities/{entity_id}`.

## 27c. feat(api): add an entity

Branch `feat/451-entity-api`, base `feat/451-entity-reads`. Closes [#451](https://github.com/pvliesdonk/whatshisname/issues/451). Done: [#495](https://github.com/pvliesdonk/whatshisname/pull/495).

`POST .../entities` with `request_id`, and what every write shares: the fingerprint, the answer to a repeat, a database that cannot save, and the check that a write says what makes it safe (API design, section 11).

What sections 28 and 29 can rely on:

- `Title` and `Summary` in `whatshisname.api.schemas` are what a user may give; a correction takes the same two. A body is a `RequestBody`.
- `saving()` in `whatshisname.api.writes` answers the 503, for any write.
- `tests/api/test_conventions.py` fails for a write whose body does not require `request_id`, `based_on` or `follows`.
- `find_entity_added_by` finds only an entity. The first other thing that is added with a `request_id` has to say what `request-id-reused` shows when the value was used for something of another kind.

## 28a. feat(storage): correct an entity, unless someone else did since

Branch `feat/452-correction`, base `feat/451-entity-api`. Refs [#452](https://github.com/pvliesdonk/whatshisname/issues/452). Done: [#496](https://github.com/pvliesdonk/whatshisname/pull/496).

Sections 28 and 29 were one pull request each until 24 December 2026, and are two each for size: what storage does, and the routes.

`correct_entity`, refused per field, with the comparison and the write in one database transaction; which positions are known.

What the sections above can rely on:

- `Position.knows` tells an unknown position, for a correction and for the history.
- `fields_changed_since` works for any kind of thing that has an `id`.

## 28b. feat(api): correct an entity's title or summary

Branch `feat/452-correct-entity`, base `feat/452-correction`. Closes [#452](https://github.com/pvliesdonk/whatshisname/issues/452). Done: [#497](https://github.com/pvliesdonk/whatshisname/pull/497).

`PATCH .../entities/{entity_id}` with `based_on`, the text of a position read back, and the 409 `changed-since`.

What the sections above can rely on:

- `Position` in `whatshisname.api.schemas` is what a client may hand back, for a parameter too; `position_from_text` reads it, and gives None for text no position is written as, which is as good as unknown.
- `problem_response` leaves out a member nobody set, so a problem's `data` can have some fields of a model.

## 29a. feat(storage): read a campaign's history

Branch `feat/453-read-history`, base `feat/452-correct-entity`. Refs [#453](https://github.com/pvliesdonk/whatshisname/issues/453). Done: [#498](https://github.com/pvliesdonk/whatshisname/pull/498).

**A change to a user must never be in a campaign's history**, which would show that user's issuer and subject to whoever reads it (decision [0018](../../decisions/0018-shape-of-a-change.md)). No table can hold that, since a user carries no campaign. `find_or_add_user`, the one place that writes users, names no campaign; this part has `record_change` refuse one, and tests that a campaign's history shows no user's version.

The changes of a campaign and of an entity, a page at a time, from either end, with every thing each touched and the fields that differ from before.

What section 29b can rely on:

- `read_changes` gives a page and whether there are more; `Stretch` says from which change and which way. Whether a position or a cursor is known is for `Position.knows`, before it.
- `VERSIONS_IN_A_CAMPAIGN` names every kind there can be. The route has to know how each becomes its `value`, with a test that fails for one it does not know.
- Storage keeps yes and no as 1 and 0; the API turns them.

## 29b. feat(api): read the campaign's history

Branch `feat/453-history`, base `feat/453-read-history`. Closes [#453](https://github.com/pvliesdonk/whatshisname/issues/453). Done: [#499](https://github.com/pvliesdonk/whatshisname/pull/499).

`GET .../changes` and `GET .../entities/{entity_id}/changes`, in pages, and what came after a position; an unknown position is 410.

## 30. test(api): generate requests from the API's description

Branch `test/22-generated-requests`, base `feat/453-history`. Closes [#22](https://github.com/pvliesdonk/whatshisname/issues/22).

Schemathesis, in process, with a fixed seed and known data; each adjusted check has its reason beside it.

What it will meet:

- **To get past the 404s and 403s a request needs known data**: a campaign's `campaign_id`; an `entity_id` in that campaign; for `POST .../entities` a `list_id` of the same campaign; a user who has a member there, not archived, and the header `X-Requested-With` (`REQUEST_HEADER`) on every write. `add_member` in `tests/support/campaigns.py` and the fixture `writer` in `tests/api/test_entities.py` have these. `make_first_campaign` makes the campaign and its lists.
- **A position has to come from an answer.** A made-up `based_on`, `after` or `cursor` of the described form is an unknown position: a 409 `changed-since` for a correction that would change something, a 410 for the history. A `cursor` is the `next` of an answer with more than 50 changes.
- **Deliberate refusals of a request that fits the description**: 404 for an identifier that names nothing; 409 `request-id-reused` for a `request_id` that was sent before with something else; 409 `changed-since`; 410 `position-unknown`; and 422 for `after` and `cursor` together, which the description says in words only.
- **Deliberate successes that a check may take for a mistake**: a correction with only `based_on` is a 200; a repeated `request_id` with the same content is a 200 where the first was a 201.
- **The patterns end in `$`.** In Python's `re` that also matches before a line feed at the end, and in the server's it does not. A generator that uses `re` can so make a `summary` or a position that ends in one, which the server rightly refuses with a 422.
- **Every write stays**: nothing removes an entity, so a run's writes add up in its database.
