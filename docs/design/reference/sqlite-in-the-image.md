---
type: Reference
title: The SQLite a Python 3.15 server gets in its container image, and the routes to the latest release
description: Which SQLite release is current and how often one comes; which SQLite, with which compile options and whether loadable extensions work, each route gives a Python 3.15 server in a container (the python:3.15-slim base, uv's managed Python, a build of the amalgamation, wheels that bundle SQLite, Alpine); and what a bot such as Renovate can see of each.
subject_version: "SQLite 3.55.0 (7 December 2026); python:3.15-slim at sha256:b70a7fb3 (Python 3.15.3, Debian 13, SQLite 3.46.1); the python-build-standalone CPython 3.15.3 that uv 0.13.17 installs (release 20261208 by its notes), and 3.15.2 from uv 0.13.7; sqlean.py 3.55.0, apsw 3.55.0.0, pysqlite3 0.6.2; python:3.15-alpine (Alpine 3.25.1)"
valid_for: "SQLite 3.5x; python-build-standalone and uv as of December 2026; Debian 13 (trixie)"
generated:
  by: process:researching-references
  at: 2026-12-22T07:40:00+01:00
stale_after: 2027-06-22T07:40:00+01:00
verified:
  - by: process:researching-references
    at: 2026-12-22T07:45:11+01:00
status: stable
sources:
  - id: sqlite-chronology
    title: SQLite, "History Of SQLite Releases"
    resource: https://www.sqlite.org/chronology.html
    accessed: 2026-12-22
  - id: sqlite-changes
    title: SQLite, "Release History Of SQLite"
    resource: https://www.sqlite.org/changes.html
    accessed: 2026-12-22
  - id: sqlite-download
    title: SQLite Download Page
    resource: https://www.sqlite.org/download.html
    accessed: 2026-12-22
  - id: sqlite-versions
    title: SQLite, "Version Numbers in SQLite"
    resource: https://www.sqlite.org/versionnumbers.html
    accessed: 2026-12-22
  - id: sqlite-compile
    title: SQLite, "Compile-time Options"
    resource: https://www.sqlite.org/compile.html
    accessed: 2026-12-22
  - id: sqlite-loadext
    title: SQLite, "Run-Time Loadable Extensions" (§2)
    resource: https://www.sqlite.org/loadext.html
    accessed: 2026-12-22
  - id: sqlite-howto
    title: SQLite, "How To Compile SQLite" (§1)
    resource: https://www.sqlite.org/howtocompile.html
    accessed: 2026-12-22
  - id: sqlite-c
    title: SQLite 3.55.0 amalgamation, sqlite3.c in sqlite-autoconf-3550000.tar.gz
    resource: https://www.sqlite.org/2026/sqlite-autoconf-3550000.tar.gz
    accessed: 2026-12-22
  - id: sqlite-tags
    title: SQLite source mirror on GitHub, version tags (git ls-remote --tags)
    resource: https://github.com/sqlite/sqlite
    accessed: 2026-12-22
  - id: debian-madison
    title: Debian madison, sqlite3 versions per suite
    resource: https://qa.debian.org/madison.php?package=sqlite3&text=on
    accessed: 2026-12-22
  - id: debian-security
    title: Debian security tracker, source package sqlite3
    resource: https://security-tracker.debian.org/tracker/source-package/sqlite3
    accessed: 2026-12-22
  - id: debian-backports
    title: Debian Backports, "Instructions"
    resource: https://backports.debian.org/Instructions/
    accessed: 2026-12-22
  - id: docker-python
    title: docker-library/python, 3.15/slim-trixie/Dockerfile
    resource: https://github.com/docker-library/python/blob/master/3.15/slim-trixie/Dockerfile
    accessed: 2026-12-22
  - id: py-sqlite3
    title: Python 3.15 documentation, sqlite3 (Connection.enable_load_extension, Connection.autocommit)
    resource: https://docs.python.org/3.15/library/sqlite3.html
    accessed: 2026-12-22
  - id: pbs-releases
    title: python-build-standalone releases 20250818 to 20261215 (release notes)
    resource: https://github.com/astral-sh/python-build-standalone/releases
    accessed: 2026-12-22
  - id: pbs-build-sqlite
    title: python-build-standalone, cpython-unix/build-sqlite.sh
    resource: https://github.com/astral-sh/python-build-standalone/blob/main/cpython-unix/build-sqlite.sh
    accessed: 2026-12-22
  - id: pbs-build-cpython
    title: python-build-standalone, cpython-unix/build-cpython.sh (configure flags)
    resource: https://github.com/astral-sh/python-build-standalone/blob/main/cpython-unix/build-cpython.sh
    accessed: 2026-12-22
  - id: pbs-downloads
    title: python-build-standalone, pythonbuild/downloads.json (the sqlite item)
    resource: https://github.com/astral-sh/python-build-standalone/blob/main/pythonbuild/downloads.json
    accessed: 2026-12-22
  - id: uv-python
    title: uv documentation, "Python versions" (managed Python distributions, python-preference)
    resource: https://docs.astral.sh/uv/concepts/python-versions/
    accessed: 2026-12-22
  - id: uv-python-0-14
    title: uv documentation at tag 0.14.0, "Python versions" (upgrading Python versions, disabling automatic Python downloads)
    resource: https://github.com/astral-sh/uv/blob/0.14.0/docs/concepts/python-versions.md
    accessed: 2026-12-23
  - id: uv-downloads
    title: uv source at tag 0.14.0, crates/uv-python-managed/src/downloads.rs (the hash check) and download-metadata.json
    resource: https://github.com/astral-sh/uv/blob/0.14.0/crates/uv-python-managed/src/downloads.rs
    accessed: 2026-12-23
  - id: uv-env
    title: uv documentation, "Environment variables" (UV_PYTHON_CPYTHON_BUILD, UV_PYTHON_INSTALL_DIR)
    resource: https://docs.astral.sh/uv/reference/environment/
    accessed: 2026-12-22
  - id: uv-changelog
    title: uv changelog for 0.13.x
    resource: https://github.com/astral-sh/uv/blob/main/changelogs/0.13.x.md
    accessed: 2026-12-22
  - id: uv-docker-example
    title: astral-sh/uv-docker-example, standalone.Dockerfile
    resource: https://github.com/astral-sh/uv-docker-example/blob/main/standalone.Dockerfile
    accessed: 2026-12-22
  - id: setup-uv
    title: astral-sh/setup-uv, README (inputs) and src/version/resolve.ts
    resource: https://github.com/astral-sh/setup-uv
    accessed: 2026-12-22
  - id: pypi-pysqlite3-binary
    title: PyPI, pysqlite3-binary (JSON API)
    resource: https://pypi.org/pypi/pysqlite3-binary/json
    accessed: 2026-12-22
  - id: pypi-pysqlite3
    title: PyPI, pysqlite3 (JSON API)
    resource: https://pypi.org/pypi/pysqlite3/json
    accessed: 2026-12-22
  - id: pysqlite3-readme
    title: coleifer/pysqlite3, README
    resource: https://github.com/coleifer/pysqlite3/blob/master/README.md
    accessed: 2026-12-22
  - id: pypi-sqlean
    title: PyPI, sqlean.py (JSON API and description)
    resource: https://pypi.org/pypi/sqlean.py/json
    accessed: 2026-12-22
  - id: pypi-apsw
    title: PyPI, apsw (JSON API)
    resource: https://pypi.org/pypi/apsw/json
    accessed: 2026-12-22
  - id: apsw-install
    title: APSW 3.55.0.0 documentation, "Installation and customization"
    resource: https://rogerbinns.github.io/apsw/install.html
    accessed: 2026-12-22
  - id: apsw-differences
    title: APSW 3.55.0.0 documentation, "sqlite3 module differences"
    resource: https://rogerbinns.github.io/apsw/pysqlite.html
    accessed: 2026-12-22
  - id: pypi-sqlite-vec
    title: PyPI, sqlite-vec (JSON API)
    resource: https://pypi.org/pypi/sqlite-vec/json
    accessed: 2026-12-22
  - id: sqlite-vec-readme
    title: asg017/sqlite-vec, README
    resource: https://github.com/asg017/sqlite-vec/blob/main/README.md
    accessed: 2026-12-22
  - id: alpine-edge
    title: Alpine packages, sqlite-libs on edge (x86_64)
    resource: https://pkgs.alpinelinux.org/packages?name=sqlite-libs&branch=edge&arch=x86_64
    accessed: 2026-12-22
  - id: renovate-deb
    title: Renovate documentation, Deb datasource
    resource: https://docs.renovatebot.com/modules/datasource/deb/
    accessed: 2026-12-22
  - id: renovate-python-version
    title: Renovate documentation, Python Version datasource
    resource: https://docs.renovatebot.com/modules/datasource/python-version/
    accessed: 2026-12-22
  - id: renovate-github-releases
    title: Renovate documentation, GitHub Releases datasource
    resource: https://docs.renovatebot.com/modules/datasource/github-releases/
    accessed: 2026-12-22
  - id: renovate-github-tags
    title: Renovate documentation, GitHub Tags datasource
    resource: https://docs.renovatebot.com/modules/datasource/github-tags/
    accessed: 2026-12-22
---

# The SQLite a Python 3.15 server gets in its container image, and the routes to the latest release

Python's `sqlite3` module runs whatever SQLite library its interpreter was
built or linked with, so the SQLite a server gets is decided by how the image
gets its Python. This page records which SQLite release is current, what each
way of getting one into a Python 3.15 container gives (version, compile
options, loadable extensions), and what an update bot can see of it. The owner
asked on research issue #390 for "the latest available today"; a loadable
vector-search extension (`sqlite-vec`) is the extension tried here. The page
records how the world behaves; it decides nothing for the notebook.

Observations ran on 22 December 2026 on x86_64 Linux. "The image" is
`python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d`,
the digest the `Dockerfile` pins. The scripts named in `[observed: ...]`
markers are in the working notes on issue #390, not in this repository,
each described where used:
`probe.py` and `probe_mod.py <module>` print
the SQLite version, `PRAGMA compile_options`, the result of
`enable_load_extension(True)`, and whether `sqlite-vec` 0.1.9's
`vec0.so` loads through `Connection.load_extension`.

## Scope

- Covers: the current release and the cadence; the SQLite of the image and of
  Debian's other suites; uv's managed Python (python-build-standalone);
  building the amalgamation into the image; the wheels pysqlite3,
  pysqlite3-binary, sqlean.py and apsw; Alpine; loadable extensions in each;
  which datasource and release dates a bot sees.
- Does not cover: performance, other architectures (arm64), Windows and
  macOS, the SQLite features themselves (other pages of this bundle), and
  how `sqlite-vec` behaves once loaded.
- Depended on by: `Dockerfile`, `[tool.uv]` in `pyproject.toml`,
  `src/whatshisname/storage/engines.py`, `tests/test_sqlite.py`, the
  `image-check` target of the `Makefile`, and
  `docs/design/architecture.md` § Image. Informed research issue #390; [container-image-ci](container-image-ci.md) covers the
  image's build, [renovate](renovate.md) the update bot.

## Claims

### The latest release and how often one comes

- SQLite 3.55.0, released 7 December 2026, is the newest release on the
  chronology, the release-history page and the download page; the download page
  offers `sqlite-autoconf-3550000.tar.gz` with SHA3-256
  `21ba7950...a27`. [source: sqlite-chronology] [source: sqlite-changes]
  [source: sqlite-download]
- Feature releases (3.Y.0) in the last fourteen months: 3.51.0 (4 November
  2025), 3.52.0 (6 March 2026), 3.53.0 (9 April 2026), 3.54.0 (9 October
  2026), 3.55.0 (7 December 2026), with patch releases (3.Y.Z) between them.
  [source: sqlite-chronology]
- Older lines also get patch releases: the chronology lists 3.53.6 and 3.53.7
  (13 November and 4 December 2026) and 3.50.8 and 3.44.7 (13 November 2026)
  after 3.54.0. The release-history page does not list them, their
  `releaselog` pages answer 404, and of the four only `version-3.53.7` is
  a tag on the GitHub mirror (no `version-3.53.5`, `3.53.6`, `3.50.5` to
  `3.50.8` or `3.44.7`).
  [source: sqlite-chronology] [source: sqlite-changes] [source: sqlite-tags]
- "The first number X is only increased when there is a change that breaks
  backward compatibility", and the developers plan to support "the current
  SQLite database file format, SQL syntax, and C interface through at least
  the year 2050"; Y "is incremented for any change that breaks forward
  compatibility by adding new features". [source: sqlite-versions]
- So a database file written by a newer 3.Y can use a feature an older
  library cannot read; going back to an older library is not promised.
  This is an inference from the sentence above.

### Loadable extensions: two switches and a flag

- CPython's `sqlite3` "is not built with loadable extension support by
  default"; `--enable-loadable-sqlite-extensions` at configure time gives
  `Connection.enable_load_extension`. [source: py-sqlite3]
- SQLite itself has the mechanism unless built with
  `SQLITE_OMIT_LOAD_EXTENSION`, and "for security reasons, extension
  loading is turned off by default" on each connection until the
  application enables it. [source: sqlite-compile] [source: sqlite-loadext]
- `SQLITE_ENABLE_LOAD_EXTENSION` is not in the compile-options page. In
  `sqlite3.c` it only adds `ENABLE_LOAD_EXTENSION` to the
  `compile_options` list and sets `SQLITE_LoadExtension` on new
  connections; the SQL function `load_extension()` checks a separate flag,
  `SQLITE_LoadExtFunc`. [source: sqlite-c] (lines 23737, 196151, 138921 of
  the 3.55.0 amalgamation)
- So the absence of `ENABLE_LOAD_EXTENSION` from `PRAGMA compile_options`
  does not mean extensions cannot load: in every route below that lacks it,
  `enable_load_extension(True)` succeeded, and `sqlite-vec` loaded in
  each except Alpine, where it could not be installed.
  [observed: `probe_mod.py`, every route below]
- On a fresh connection, before `enable_load_extension(True)`, the SQL
  function `load_extension()` was refused with `not authorized` both in
  the image (Debian's build, which lists `ENABLE_LOAD_EXTENSION`) and in
  python-build-standalone's 3.55.0 and sqlean.py 3.55.0.
  [observed: `default_load.py`, which calls `select load_extension(?)` on
  a new connection]
- The C interface differs: `Connection.load_extension(path)` on a fresh
  connection loaded `sqlite-vec` in the image (Debian's build) and was
  refused with `not authorized` in python-build-standalone's 3.55.0.
  [observed: `default_load_c.py`, the same without the SQL function]
- `sqlite-vec` 0.1.9 (31 March 2026; pre-releases up to 0.1.10a4, 18 May
  2026) ships `py3-none` wheels for manylinux x86_64 and aarch64, macOS
  and Windows, none for musl; its README says it "is a pre-v1, so expect
  breaking changes". [source: pypi-sqlite-vec] [source: sqlite-vec-readme]

### Route 1: Debian's package, in the image and in Debian's other suites

- The image is Debian 13 (trixie) with Python 3.15.3; its `_sqlite3`
  extension links `libsqlite3.so.0` from `/lib/x86_64-linux-gnu`, which
  is package `libsqlite3-0` 3.46.1-7+deb13u2 (SQLite 3.46.1, released 13
  August 2024). [observed: `probe.py` in the image; `ldd` on
  `_sqlite3.cpython-315-x86_64-linux-gnu.so`; `dpkg -l`]
- The official image builds CPython from source on `debian:trixie-slim`
  against `libsqlite3-dev`, with `--enable-loadable-sqlite-extensions`.
  [source: docker-python]
- Debian's suites on 22 December 2026: trixie 3.46.1-7+deb13u2, forky
  (testing) 3.54.1-2, sid 3.55.0-1; trixie-backports has none.
  trixie-backports takes packages "backported from Debian testing (forky)".
  [source: debian-madison] [source: debian-backports]
- Debian's security tracker lists 32 open issues for `sqlite3` (not
  counting those marked unimportant); trixie is marked vulnerable for 29,
  each "(no DSA)", forky for 15, sid for 5. [source: debian-security]
- Adding forky to the image's sources and installing `libsqlite3-0` from
  it replaced only that package (it needs `libc6 (>= 2.38)`; the image has
  glibc 2.41), and Python's `sqlite3` then reported 3.54.1 with loading
  working. sid was not installed. [observed: `debian_sid.sh`: a
  `forky sid` line in the apt sources, `apt-get install -s -t forky`, then the
  install and `probe_mod.py`]

### Route 2: uv's managed Python (python-build-standalone)

- uv downloads CPython "from the Astral python-build-standalone project";
  `python-preference` defaults to `managed`, and `only-managed` never
  uses a system Python. [source: uv-python]
- python-build-standalone builds SQLite from `sqlite-autoconf` with
  `--disable-shared` into `libsqlite3.a`, adding `ENABLE_DBSTAT_VTAB`,
  `ENABLE_FTS3`, `ENABLE_FTS3_PARENTHESIS`, `ENABLE_FTS4`,
  `ENABLE_FTS5`, `ENABLE_GEOPOLY` and `ENABLE_RTREE`; CPython 3.12 and
  later are configured with `--enable-loadable-sqlite-extensions`.
  [source: pbs-build-sqlite] [source: pbs-build-cpython] (line 425)
- Its `downloads.json` pins `sqlite-autoconf-3550000.tar.gz`; release
  20261208 (published 9 December 2026) moved "SQLite 3.54.1 -> 3.55.0"
  together with "CPython 3.15.2 -> 3.15.3". [source: pbs-downloads]
  [source: pbs-releases]
- Its SQLite moves irregularly. Release notes since August 2025 name SQLite
  in 20250902 (3.50.4, "for CVE-2025-6965"), 20260602 (3.50.4 -> 3.53.1),
  20261123 (written "3.54.1 -> 3.54.1") and 20261208 (3.55.0): it stayed on
  3.50.4 from September 2025 to June 2026 while SQLite released 3.51.0 to
  3.53.0. The notes are an incomplete record: none names the move from
  3.53.1 to 3.54.x, and one page of the listing did not load.
  [source: pbs-releases] [source: sqlite-chronology]
- A uv release knows a fixed list of builds. uv 0.13.15 (12 December 2026)
  added "CPython 3.14.11 and 3.15.3". uv 0.13.7 (3 November 2026), the
  version the `Dockerfile` pins, offers 3.15.0 to 3.15.2 only, installs
  3.15.2 for `3.15`, and that build reports SQLite 3.53.1; with
  `UV_PYTHON_CPYTHON_BUILD=20261208` it answers "No download found".
  [source: uv-changelog] [observed: `uvx --from uv==0.13.7 uv python list
  3.15 --all-versions --only-downloads` on the host; `pip install
  uv==0.13.7` in the image, then `uv python install 3.15
  --managed-python`, with and without the variable]
- uv 0.13.17 installs 3.15.3 for `3.15`, which reports SQLite 3.55.0. Its
  `_sqlite3` is a shared module that links no `libsqlite3` (SQLite is
  inside it); `enable_load_extension(True)` works and `sqlite-vec` loads.
  [observed: `probe_mod.py` with uv 0.13.17's 3.15.3 in the image; `ldd`
  lists only libc, libm, libdl, libpthread]
- An installed managed Python stays as installed: the development host's
  3.15.2 still reports SQLite 3.53.1 under uv 0.13.17.
  [observed: `probe.py` run with `uvx --from 'uv>=0.13.7,<0.14' uv run
  --no-project --python 3.15` on the host]
- `uv python upgrade 3.15` installs the newest patch release that uv knows
  and keeps the older one; environments made on the minor version follow,
  "automatically upgraded to the new patch", while one made on a named patch
  release does not. [source: uv-python-0-14] `uv python install 3.15` leaves an installed
  3.15.2 as it is. [observed: with uv 0.14.0 on 23 December 2026, an
  environment `uv sync` made on 3.15.2 (SQLite 3.53.1) reported the same after
  `uv python install 3.15`, and 3.15.3 (SQLite 3.55.0) after `uv python
  upgrade 3.15`, with no new sync]
- With `python-preference = "only-managed"` in `[tool.uv]`, `uv sync` replaced
  an environment made on the system's Python with one on a managed Python;
  without it, it kept the system's. [observed: uv 0.14.0, 23 December 2026, a
  scratch project with Arch's Python 3.14.10]
- `python-downloads = "manual"` allows Python downloads only "during `uv python
  install`". [source: uv-python-0-14]
- uv compares a downloaded Python with the SHA-256 its own list of builds gives
  and refuses another one; the list gives one for CPython 3.15.3 on x86_64
  Linux. [source: uv-downloads]
- setup-uv takes the uv version from `required-version` in
  `pyproject.toml` and resolves a range to the highest match by default
  (`resolution-strategy: "highest"`); `cache-python` defaults to false.
  [source: setup-uv] It also sets `UV_PYTHON_INSTALL_DIR` to an empty folder
  of its own, so a GitHub-hosted runner starts without a managed Python. With
  `>=0.14.0,<0.15.0` CI got uv 0.14.0, which downloaded its own
  CPython 3.15.3 and ran the tests on it, `tests/test_sqlite.py` (SQLite
  3.55.0 or later) included; the image job's check printed SQLite 3.55.0.
  [observed: logs of the jobs "Tests and coverage (server)" and "Image" of CI
  run 51349538898, 23 December 2026]
- `UV_PYTHON_INSTALL_DIR` sets where managed Pythons go, and
  `UV_PYTHON_CPYTHON_BUILD` pins "the build date (e.g., "20250814")".
  [source: uv-env]
- Astral's example multi-stage `Dockerfile` installs Python with
  `UV_PYTHON_INSTALL_DIR=/python` and `UV_PYTHON_PREFERENCE=only-managed`
  in `ghcr.io/astral-sh/uv:trixie-slim`, then copies `/python` and the
  application with its virtual environment into `debian:trixie-slim`.
  [source: uv-docker-example]
- That shape works for this subject: a builder from
  `ghcr.io/astral-sh/uv:0.13.17-trixie-slim@sha256:9de07888...` that
  installs 3.15 and a virtual environment with `sqlite-vec`, copied into
  `debian:trixie-slim` with no Python of its own and run under a non-root
  account, reported Python 3.15.3, SQLite 3.55.0, loading working and
  `vec_version()` v0.1.9. That image was 179 MB, of which
  `debian:trixie-slim` is 79 MB and the managed Python 106 MB on disk;
  the image (`python:3.15-slim`) is 147 MB. [observed: `multistage/Dockerfile`, built and run with
  `probe_mod.py`]

### Route 3: building SQLite into the image

- SQLite's own build for Unix is `./configure && make`, with no required
  dependencies. [source: sqlite-howto]
- In the image, building `sqlite-autoconf-3550000` with
  `./configure --prefix=/usr/local` and `make install`, then
  `ldconfig`, made the unchanged `_sqlite3` load
  `/usr/local/lib/libsqlite3.so.0` (3.55.0) instead of Debian's: Python
  reported 3.55.0, loading worked and `sqlite-vec` loaded. The download's
  SHA3-256 matched the download page. [observed: `build_amalgamation.sh`:
  gcc, make and libc6-dev from apt, then the build with
  `CFLAGS=-O2 -DSQLITE_ENABLE_FTS5 -DSQLITE_ENABLE_RTREE`]
- That build's `configure` offers `--disable-load-extension`, `--fts5`,
  `--rtree`, `--session` and `--all` ("fts4 fts5 rtree geopoly session
  dbpage dbstat carray"); without them the options are few (the table
  below). [observed: `./configure --help` in `build_amalgamation.sh`]
- Python's `_sqlite3` in the image was compiled against 3.46.1's headers;
  that it then leaves out what CPython guards by SQLite version at compile
  time is an inference, not checked.

### Route 4: wheels that bundle SQLite

- pysqlite3-binary's newest release is 0.5.4.post2 (3 December 2025) with
  wheels for CPython 3.8 to 3.14 only; `pip install --only-binary=:all:`
  in the image finds none. [source: pypi-pysqlite3-binary]
  [observed: `pip install` in the image]
- pysqlite3's README says a self-contained wheel exists "starting with
  version 0.6.0" and that new development happens in `cysqlite`.
  pysqlite3 0.6.2 (5 November 2026) has cp315 wheels and bundles SQLite
  3.54.1. [source: pysqlite3-readme] [source: pypi-pysqlite3]
  [observed: `probe_mod.py pysqlite3.dbapi2`]
- sqlean.py describes itself as a drop-in replacement for the standard
  library's `sqlite3` module; 3.55.0 (8 December 2026) has cp315 wheels, the one
  before it is 3.54.1.0 (26 November 2026), and the one before that
  3.50.4.5 (25 October 2025). [source: pypi-sqlean]
- apsw 3.55.0.0 (14 December 2026) has cp315 and cp315t wheels; from PyPI
  "the corresponding SQLite version is embedded privately inside", and apsw
  "provides access in whatever way is normal for SQLite" rather than the
  DB-API. [source: pypi-apsw] [source: apsw-install] [source:
  apsw-differences]
- sqlean.py 3.55.0, apsw 3.55.0.0 and pysqlite3 0.6.2 each reported their
  SQLite, allowed `enable_load_extension(True)` and loaded `sqlite-vec`.
  [observed: `probe_mod.py sqlean`, `probe_mod.py apsw`,
  `probe_mod.py pysqlite3.dbapi2` in the image]
- sqlean.py 3.55.0 and pysqlite3 0.6.2 reject `connect(...,
  autocommit=False)` with `TypeError` and have no `blobopen`; both
  support `backup`. The image's own `sqlite3` has all three
  (`autocommit` came in Python 3.12). [observed: `wheel_api.py`]
  [source: py-sqlite3]

### Route 5: Alpine

- `python:3.15-alpine` (pulled 22 December 2026 as
  `sha256:13776e2c...`) is Alpine 3.25.1 with `sqlite-libs`
  3.54.1-r0; its `sqlite3` reports 3.54.1 and loading works. Alpine edge
  has 3.55.0-r0. [observed: `probe_mod.py` in that image]
  [source: alpine-edge]
- `sqlite-vec` has no musl wheel, so `pip install sqlite-vec==0.1.9`
  fails there. [observed: same run] [source: pypi-sqlite-vec]

### Compile options that differ between the routes

From `PRAGMA compile_options` (apsw: `apsw.compile_options`); FTS5, RTREE
and math functions are in every route's list.
[observed: `probe.py` and `probe_mod.py` in each route above]

| Option | Debian 3.46.1 | uv / pbs 3.55.0 | own build 3.55.0 | sqlean.py 3.55.0 | apsw 3.55.0 | pysqlite3 3.54.1 | Alpine 3.54.1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ENABLE_SESSION`, `ENABLE_PREUPDATE_HOOK` | yes | no | no | no | yes | no | yes |
| `ENABLE_DBSTAT_VTAB` | yes | yes | no | yes | yes | no | yes |
| `ENABLE_FTS3`, `ENABLE_FTS4` | yes | yes | no | yes | yes | yes | yes |
| `ENABLE_GEOPOLY` | no | yes | no | yes | yes | no | yes |
| `ENABLE_STAT4` | no | no | no | yes | yes | yes | no |
| `ENABLE_COLUMN_METADATA` | yes | no | no | no | yes | no | yes |
| `SECURE_DELETE` | yes | no | no | no | no | no | yes |
| `USE_URI` | yes | no | no | yes | no | yes | yes |
| `ENABLE_LOAD_EXTENSION` listed | yes | no | no | no | no | yes | no |
| `MAX_VARIABLE_NUMBER` | 250000 | 32766 | 32766 | 250000 | 32766 | 250000 | 250000 |

### What an update bot sees

- In the table of values of Renovate's `deb` and `python-version`
  datasources, "Release timestamp support" is No; for `github-releases`
  and `github-tags` it is Yes. [source: renovate-deb]
  [source: renovate-python-version] [source: renovate-github-releases]
  [source: renovate-github-tags]
- The `dockerfile` manager finds packages pinned in `apt-get install`
  lines but skips them "with skipReason: unknown-registry" until a
  `packageRules` rule sets `registryUrls` for the suite.
  [source: renovate-deb]
- With uv's managed Python, SQLite is not a dependency any manager reads:
  it changes when the uv version changes (route 2), and the uv image in the
  `Dockerfile` is already a `docker` dependency. A
  `UV_PYTHON_CPYTHON_BUILD` value would match python-build-standalone's
  release tags, a `github-releases` lookup; no such custom manager was
  tried. [source: uv-env] [source: renovate-github-releases]
- SQLite's GitHub mirror tags each release `version-3.Y.Z` (up to
  `version-3.55.0` on 22 December 2026), which a `github-tags` lookup
  could read; sqlite.org's download URL carries the year and encodes the
  version (`/2026/sqlite-autoconf-3550000.tar.gz`), with a SHA3-256 sum.
  No custom manager was tried. [source: sqlite-tags] [source: sqlite-download]
- The wheels are PyPI packages that `pep621` and `uv.lock` would carry
  like any other dependency. [source: pypi-sqlean] [source: pypi-apsw]

## Where this project departs from the subject

Nothing departs. Since #440 the image takes route 2, as development and CI
do: `python-preference = "only-managed"`, uv 0.14 and its Python 3.15.3 with
SQLite 3.55.0. Before, the image took route 1. How the three are held to
3.55.0 or later: [architecture](../architecture.md), Image.

## Not covered

- arm64: every observation ran on x86_64; python-build-standalone, the
  wheels and Alpine publish arm64 builds that were not run.
- What CPython's `_sqlite3` leaves out when compiled against older SQLite
  headers and run with a newer library (route 3); reading
  `Modules/_sqlite` would settle it.
- Whether SQLite 3.53.x is a maintained line or the patch releases on old
  lines are one-off: no SQLite page says so.
- `cysqlite` (0.4.1, cp315 wheels) was found but not observed.
- Debian's guidance on mixing suites was not read (its wiki page did not
  load).
