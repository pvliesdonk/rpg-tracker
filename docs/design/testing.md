# Testing

This page records the project's decisions about the shape of its tests. The
practice they rest on, read from primary sources, is in
[test sizes and levels](reference/test-sizes-and-levels.md),
[unit test design and test doubles](reference/unit-test-design-and-doubles.md),
[pytest test design](reference/pytest-test-design.md) and
[property-based testing, coverage and mutation testing](reference/python-property-and-coverage-testing.md).
The policy also follows the test, coverage and warnings criteria of the
OpenSSF Best Practices badge, recorded in
[OpenSSF Best Practices criteria on tests](reference/openssf-best-practices-testing.md).
The practice of this repository's stack is in
[testing a FastAPI application in-process](reference/fastapi-in-process-tests.md),
[Vitest, Testing Library and Svelte 5 component tests](reference/client-component-tests.md),
[testing a SvelteKit single-page app](reference/sveltekit-static-testing.md) and
[Playwright browser tests](reference/playwright-browser-tests.md).
The owner's decisions are in the [foundation design](../superpowers/specs/2026-12-13-repo-foundation-design.md), section 7, and on
[#406](https://github.com/pvliesdonk/whatshisname/issues/406) and [#407](https://github.com/pvliesdonk/whatshisname/issues/407).

Each new or changed test follows the rules below; the `writing-tests` skill
(`.agents/skills/writing-tests/SKILL.md`) applies them. The existing suite
predates them: in December 2026 the server had 638 tests, none of them
large, and the client 377 Vitest tests and 149 browser tests, each run in
two engines. [#407](https://github.com/pvliesdonk/whatshisname/issues/407) audits it against these rules.

## Test sizes

A test's size is defined by the resources it uses, as Google defines it, not
by how much code it covers.

- **Small:** one process and one thread. It may not sleep, start a
  subprocess, open a socket, or touch the disk except through a hermetic
  in-memory stand-in. Whatever does I/O is replaced by a test double. It
  also finishes in under 100 ms: size caps time as well as resources, as
  Google's sizes do, so a pure test that runs longer, such as the long
  lengths of an exhaustive sweep, is medium (#2861).
- **Medium:** one machine. It may start subprocesses (git), threads (a
  `Vault` starts its writer thread), localhost servers and real files. A
  test that reads the real clock is medium too: one that bounds a
  computation's elapsed time, because that bound is the only observable of
  the slowdown it guards, says so beside its marker (#2861).
- **Large:** anything else, including the Docker PostgreSQL fixture and a
  browser.

A test declares its size with the pytest marker `small`, `medium` or `large`,
registered in `pyproject.toml` under `--strict-markers`, so `-m small` or
`-m "not large"` selects by size. During the setup and call phases of a test
marked `small`, the plugin `tests/fixtures/size_guard.py` fails the test when
it starts a subprocess, creates or connects an `AF_INET` or `AF_INET6` socket,
starts a `threading.Thread` or calls `time.sleep`. Unix-domain sockets stay
allowed, because asyncio's event loop opens a socket pair. It also fails the
test when it opens a file, lists a folder or changes the tree (#2859). Reading
code, the interpreter's files and installed packages stays allowed.
Session-scoped fixtures, shared infrastructure built once, set up without
that check. `os.stat` and SQLite's own file access are not guarded. A test without a
size marker is not checked until its subsystem is migrated under
[#2797](https://github.com/pvliesdonk/markdown-vault-mcp/issues/2797).

`tests/migrated_subsystems.toml` lists the migrated subsystems, each by the
source files it owns and its test files, as path patterns; a source file
belongs to one subsystem (#2858). A migration batch adds its subsystem to the
list in the pull request that migrates its tests. From then on, the plugin
`tests/fixtures/migrated_subsystems.py` fails collection when a test in one of
the subsystem's test files carries no size marker, and the subsystem's source
files have their patch coverage measured from small tests (§ Coverage).
`scripts/migrated_subsystems.py` reads the list, and a test checks that every
pattern in it still matches a file.

The `large` marker is added by `tests/fixtures/large_tests.py` to every test
that requests the `postgres_server` fixture, directly or through
`postgres_schema`, and to every test marked `browser`. A test that reaches
PostgreSQL or Docker any other way (`getfixturevalue`, a direct `docker`
call) marks itself `large`. A test that is large by that rule and also
marked `small` or `medium` fails collection (#2796).

## The level a behaviour is tested at

- Each condition of a behaviour is tested once, at the lowest level that can
  observe it, normally a small test of the unit that owns it.
- A test through the `Vault` facade checks that the units are wired together,
  not the conditions they already check.
- MCP-level and CLI-level tests check only what exists at that layer: that
  the tool or command is registered and reachable, its argument validation,
  the shape of its payload or output, and how outcomes map to results and
  errors.
- When a higher-level test finds a fault that no lower-level test caught, a
  lower-level test is added for it.

## Interfaces

- The package's export surface is strict: it is guarded by
  `tests/public_import_surface.txt`, and the library north star called for in
  [#2464](https://github.com/pvliesdonk/markdown-vault-mcp/issues/2464)
  defines it.
- Internal units are tested too, including modules with a leading
  underscore. Each unit is tested through the interface it offers its
  callers, never through another unit's internals, and never by patching
  the unit's own private helpers.

## Test doubles

- A collaborator that runs in-process without I/O is used as it is. A real
  store opened in memory, such as the SQLite keyword index on `:memory:` or
  the numpy vector store with no file, counts as one: it runs in the test's
  process and thread and touches no disk (account holder, #2783).
- A collaborator that does I/O and has no in-memory form (the filesystem,
  git, the clock, the embedding provider) is replaced by a shared fake in
  `tests/fixtures/`.
- Each shared fake passes the same contract suite as the real
  implementations, so it stays faithful: for example the store and vector
  conformance suites, and the scenarios that run against every registered
  version-control engine.
- The clock is `_clock.py`'s `Clock`: `monotonic()` for deadlines, `now()`
  as an aware UTC datetime for stamps, and `sleep()` (#2860). A unit that
  waits or retries on time takes one through a parameter that defaults to
  `SYSTEM_CLOCK`. In a small test it gets `tests/fixtures/clock.py`'s
  `FakeClock`, whose `sleep` returns at once and records the wait, and the
  test asserts on the waits instead of on elapsed time. The SQLite lock retry
  in `_fts_connection.py` is the first such unit. Asyncio deadlines and thread
  timers need virtual loop time and a scheduler, not a clock (#2889, #2890).
- A stub or an interaction assertion is used only where no fake fits, or
  where the interaction itself is the behaviour under test.
- An asyncio deadline, timeout or sleep runs on a real event loop, and its
  test is medium: no virtual-loop-time dependency is taken (account holder,
  #2889). Keep such waits short and end them on an `Event` or a future where
  the test can.

## Test policy

- Each new or changed behaviour gets a small test that would fail if the
  behaviour broke.
- Each bug fix adds a regression test that fails without the fix, at the
  lowest level that reproduces the bug.
- This policy is part of the contribution instructions in `CONTRIBUTING.md`.
  The OpenSSF badge's silver level requires a written test policy there
  (`test_policy_mandated`, `tests_documented_added`), and regression tests
  for at least half of recent bug fixes (`regression_tests_added50`).
- A test found flaky is quarantined, not retried: it gets a bug issue and
  the mark `quarantine(issue=<number>)`, which `tests/fixtures/quarantine.py`
  requires. `pyproject.toml` leaves quarantined tests out of every run that
  names no `-m` of its own, and CI runs them only on its weekly schedule, in
  a job outside `CI Success`. Fixing or deleting the test closes its issue
  (#2793).
- Every run is strict (#2794): pytest-randomly shuffles test order, with the
  seed in the run's header; every warning is an error except
  `ResourceWarning`, which is ignored until the suite's unclosed SQLite
  connections and files are fixed (#2839); pytest's `strict` mode is on; and
  pytest-timeout fails a test, fixtures included, after 300 seconds with
  every thread's stack printed.
- A pull request runs small and medium tests; large tests run after merge,
  on the weekly schedule and on manual dispatch (#2796). Three kinds of pull
  request run them as well: a release pull request, because nothing tests
  the tree again before it is tagged; one whose changed files cannot be
  listed; and, on the coverage run only, one that changes a path
  `postgres-range.yml` watches, because only large tests cover the
  PostgreSQL store and the patch-coverage gate would otherwise fail.
  The browser tests run only in the `Browser tests` job, part of
  `CI Success`, which builds the docs site and installs Chromium: on every
  event but a pull request, and on a pull request that is a release, whose
  changed files cannot be listed, or that changes what they cover, the
  configuration generator or the served vault app (#2849).
  `scripts/test_selection.py` makes both choices. A pull request's total
  coverage therefore leaves the large tests out; the whole-suite total is
  the one a push run measures.
- Property tests run deterministically on every change, under Hypothesis's
  built-in `ci` profile, and with ten times the examples and fresh inputs
  under the `nightly` profile in the `Property tests` workflow (#2795): on
  every push to `main` and `release/**`, so each commit a release can be cut
  from has its own run, which Release Prepare requires (#2843), and weekly as
  a backstop (#2842). Work lands in bursts that end in a release, which a
  daily run would miss. A test's own example cap goes through `examples(n)` in
  `tests/fixtures/hypothesis_budget.py`, which scales it by the loaded
  profile, because a test's own settings take precedence over a profile.

## Coverage

- Coverage is a floor, not a target. The total gate (`fail_under = 80`) and
  the 80% patch gate in CI stop coverage from decreasing. The quality aim is
  that each behaviour is checked by a test, not that each line runs.
- The total is measured over the whole suite, because the OpenSSF badge's
  coverage criteria measure the test suites as a whole: 80% statement
  coverage for silver, and 90% statement plus 80% branch coverage for gold.
- Once a subsystem is migrated, its patch coverage is measured from small
  tests only, so that a medium or large test no longer counts towards it.
  When a pull request changes a migrated subsystem's source file, the
  coverage run runs the small tests a second time, with coverage and no total
  floor. The patch gate then checks those files against that run alone, and
  every other changed file against the whole run; the worse of the two
  results is the gate's (#2858).
- Mutation testing on changed lines, as a measure of whether tests check
  behaviour, is being trialled on one subsystem
  ([#2784](https://github.com/pvliesdonk/markdown-vault-mcp/issues/2784)).
  Whether to extend it is recorded there.

## PostgreSQL test containers

The PostgreSQL fixture normally removes its own disposable container at teardown.
After a killed pytest process (#1952), the next `start_container` also reclaims
version-labeled containers only when native Linux initial PID/user namespaces,
boot, hostname and UID match and signal zero proves the creator PID absent.
Live/reused PIDs, permission failures, foreign or legacy labels and unsupported
platforms/namespaces remain untouched. Recovery uses inspected full container
IDs, has a shared ten-second budget, and never runs on the external-DSN path.
See [container ownership evidence and limits](reference/test-postgres-container-ownership.md).
`tests/test_postgres_cleanup.py` covers the guards and a real SIGKILL regression
in the existing PostgreSQL-range CI; normal startup failure logs remain available.

