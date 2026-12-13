---
type: Reference
title: <Subject, as a reader would look it up>
description: <What was researched, one sentence>
subject_version: "<version or line the claims were checked against, e.g. 2.15>"
valid_for: "<expiry condition in the subject's terms, e.g. SvelteKit 2.x>"
generated:
  by: process:researching-references
  at: <YYYY-MM-DDTHH:MM:SS+HH:MM, the research instant with its UTC offset>
stale_after: <YYYY-MM-DDTHH:MM:SS+HH:MM, six months on for a moving target, twelve for a frozen spec>
status: stable
verified:
  - by: process:researching-references
    at: <YYYY-MM-DDTHH:MM:SS+HH:MM, when the refute pass ended>
sources:
  - id: <short-id>
    title: <Page or document title>
    resource: <https://...>
    accessed: <YYYY-MM-DD>
---

# <Title>

<!-- One paragraph: what this reference covers, what it deliberately leaves
out, and which code in this repository depends on it. -->

## Scope

- Covers: ...
- Does not cover: ...
- Depended on by: `src/rpg_tracker/<module>.py` (...),
  `docs/superpowers/specs/<design>.md` § ...

## Claims

<!-- One claim per behaviour. Each carries a marker: [source: id],
[observed: how], or [unverified: why], plus [pins: tests/<path>/test_<file>.py::test_<name>]
where a pytest test in this repository asserts the project honours it.
Keep each marker on one line, with no markup (code, emphasis, links)
inside it, or it is not read; that includes <placeholders> in angle
brackets, which read as HTML. Group the claims by facet. -->

### <Facet>

- <Claim.> [source: short-id] [pins: tests/path/test_file.py::test_name]
- <Claim.> [observed: the fixture, script or command you ran, and the version]
- <Claim.> [unverified: what would verify it]

## Where this project departs from the subject

<!-- Deliberate divergences, each linking the design section that decides
it. Empty is a valid answer; say so. -->

## Not covered

<!-- Facets the code touches that no claim settles yet, with what would
settle them. -->
