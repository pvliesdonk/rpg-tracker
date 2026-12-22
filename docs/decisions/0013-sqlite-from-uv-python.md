# 0013. The image carries the latest SQLite, through uv's managed Python

- Status: Accepted
- Date: 22 December 2026
- Decided by: the owner, in the conversation that researched issue [#390](https://github.com/pvliesdonk/whatshisname/issues/390): answering Q18 on 22 December 2026 ("I see no reason to use older versions than the latest available today", [round 2](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7939589448)) and agreeing to Q20 the same day ("All accepted.", [round 3](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7941366332)); then approving the verdict on 22 December 2026, after [#396](https://github.com/pvliesdonk/whatshisname/pull/396) merged ("Q27 was agreed. Lets do this", [comment](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7947328366)); recorded by the agent

## Context

Python's `sqlite3` runs whatever SQLite its interpreter was built or linked with, so the image's way of getting Python decides the notebook's SQLite. On 22 December 2026 the image (`python:3.15-slim`) linked Debian's SQLite 3.46.1, of August 2024, while the development host's build through uv carried 3.53.1 and CI's, by inference, 3.55.0: three releases for one notebook. STRICT tables, the trigram tokenizer's options and `subsec` each arrived in a particular release, and the design's observations were re-run on 3.55.0 (Q21).

The evidence is in one reference, read on 22 December 2026: [the SQLite a Python 3.15 server gets in its container image](../design/reference/sqlite-in-the-image.md). The [storage design](../superpowers/specs/2026-12-22-storage-design.md), section 6, holds the details.

## Options considered

The summaries below are the record writer's, from the reference and the round comments on #390.

- **Debian's package, as the image has it now.** SQLite 3.46.1 in Debian 13; Debian's security tracker marks trixie vulnerable for 29 open SQLite issues, each "(no DSA)". Taking `libsqlite3-0` from Debian testing gave 3.54.1, by mixing suites.
- **uv's managed Python (python-build-standalone) in a `debian:trixie-slim` final stage.** uv 0.13.17's Python 3.15.3 carries SQLite 3.55.0 inside its `_sqlite3` module, and loadable extensions work. Astral's example `Dockerfile` has this shape; the observed image was 179 MB, against 147 MB for `python:3.15-slim`. Its SQLite moves irregularly: it stayed on 3.50.4 from September 2025 to June 2026 while SQLite released 3.51.0 to 3.53.0.
- **Building SQLite into the image.** `./configure && make` needs no dependencies and gave 3.55.0 under the unchanged `_sqlite3`. The image then carries a compiler step and a version no update bot reads without a custom manager.
- **A wheel that bundles SQLite.** sqlean.py and apsw carry 3.55.0, pysqlite3 3.54.1. sqlean.py and pysqlite3 refuse `autocommit=False` and have no `blobopen`; apsw does not offer the DB-API.
- **Alpine.** 3.54.1, with 3.55.0 only in Alpine edge.

## Decision

The image's final stage is `debian:trixie-slim` with uv's managed Python, so development, CI and production run one SQLite: 3.55.0 today, from uv 0.13.15. Renovate moves it with uv. The server refuses to start on an SQLite older than 3.55.0 (design page, section 6). If a security fix lags in python-build-standalone, building SQLite into the image is the fallback. The image is built as a feature of its own in Storage and the API, before the first table.

## Consequences

The reasoning below is the record writer's.

- **"The latest" means the latest uv carries.** SQLite reaches the notebook only when python-build-standalone takes it and uv offers that build, which has lagged by months before. The fallback is there for a security fix; a new feature waits for uv.
- **The development host needs a fresh Python.** It reaches 3.55.0 with uv 0.13.15 or later and a fresh install of Python 3.15, since an installed managed Python keeps the SQLite it came with. The image's feature brings the project's uv range up to match.
- **Going back to an older SQLite is not promised.** A file written by a newer 3.Y may use a feature an older library cannot read, which the start-up check guards against.
- **The compile options change with the build.** uv's build has no session extension or pre-update hook, which Python's `sqlite3` does not expose anyway (decision 0007), and leaves `secure_delete` off, so a removed row's bytes stay in the file's free pages and in a copy until a `VACUUM`. The design page reads that as harmless, since the notebook keeps every earlier version on purpose; that reading is the agent's, and the owner was not asked (section 10).
- **The image grows**, by about 30 MB in the observed build.
- **Revisit** if python-build-standalone stops carrying a recent SQLite, so that the fallback becomes the rule.
