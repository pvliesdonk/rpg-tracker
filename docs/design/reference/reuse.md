---
type: Reference
title: REUSE, the specification and the tool that check each file's copyright and licence
description: Which files the REUSE Specification 3.3 covers, how REUSE.toml and comment headers give a file its licensing, what `reuse lint` checks, and how the tool behaves on this repository's file types and generated files.
subject_version: "REUSE Specification 3.3; reuse 6.3.0"
valid_for: "REUSE Specification 3.x, reuse 6.x"
generated:
  by: process:researching-references
  at: 2026-12-16T23:30:00+01:00
stale_after: 2027-06-16T23:30:00+01:00
verified:
  - by: process:researching-references
    at: 2026-12-16T23:45:00+01:00
status: stable
sources:
  - id: spec
    title: REUSE Specification – Version 3.3
    resource: https://reuse.software/spec-3.3/
    accessed: 2026-12-16
  - id: faq
    title: REUSE Frequently Asked Questions
    resource: https://reuse.software/faq/
    accessed: 2026-12-16
  - id: readme
    title: reuse-tool README
    resource: https://github.com/fsfe/reuse-tool/blob/main/README.md
    accessed: 2026-12-16
  - id: changelog
    title: reuse-tool CHANGELOG
    resource: https://github.com/fsfe/reuse-tool/blob/main/CHANGELOG.md
    accessed: 2026-12-16
  - id: lint-help
    title: "`reuse lint --help`, reuse 6.3.0"
    resource: https://pypi.org/project/reuse/6.3.0/
    accessed: 2026-12-16
---

# REUSE, the specification and the tool that check each file's copyright and licence

This page records what the REUSE Specification asks of a project and what the `reuse` tool checks, as far as this repository's licence-header check (#26) depends on them. It answers the question the foundation design left open: whether REUSE fits both languages and the generated files. It leaves out SPDX bill-of-materials output, snippets, DEP5 beyond its deprecation, and `reuse annotate`'s templates.

## Scope

- Covers: which files are covered and which are ignored, licence files, comment headers, `.license` files, `REUSE.toml` and its precedence, ignore blocks, what `reuse lint` checks, the tool's version line, licence and installation, and observations on this repository.
- Does not cover: SPDX documents, snippets, `reuse spdx`, DEP5 configuration, the Docker image.
- Depended on by: `REUSE.toml`, `LICENSES/`, the `licences` target of the `Makefile` and the `licences` job of `.github/workflows/ci.yml`; `AGENTS.md`, Conventions (the header lines); `docs/superpowers/specs/2026-12-13-repo-foundation-design.md`, section 6 (Licence).
- Not pinned: no test in this repository asserts these claims. `reuse lint` is the check itself.

## Claims

### Which files are covered

- Every file in the project is a Covered File and must have licensing information, except: the files in `LICENSES/`; files named `COPYING`, `LICENSE` or `LICENCE`, optionally followed by a dash or dot and more text; the version control system's own files; files the version control system ignores, such as those in `.gitignore`; submodules; `REUSE.toml` files; the `.reuse/` directory; symlinks and empty files; SPDX documents. [source: spec] ("Covered and ignored Files")
- So the symlinks under `.claude/skills/` and the root `LICENSE` need no licensing information, and neither does any generated output that `.gitignore` or `client/.gitignore` ignores (`client/.svelte-kit/`, `client/build/`, `client/src/lib/paraglide/`). [source: spec] ("Covered and ignored Files") [observed: `uvx reuse lint` on 2026-12-16 counted 171 files, the 179 tracked files less 7 symlinks and `LICENSE`. It still passed after `npm run build` and `make contract` wrote the ignored output]
- A tracked generated file is an ordinary Covered File. This repository's one tracked generated source, `client/src/lib/api/generated/schema.ts`, gets its two header lines from the `generate-api-schema` recipe in the `Makefile`, so regeneration keeps them. [source: spec] ("Covered and ignored Files") [observed: `make contract` passed and `reuse lint` stayed compliant, 2026-12-16]

### Licence files

- A project must include a licence file for every licence any Covered File is under, in `LICENSES/` at the root, named by the SPDX identifier plus an extension (`LICENSES/MIT.txt`), in plain text. `LICENSES/` must hold nothing else and no licence that no file uses. [source: spec] ("License Files")
- A `LICENSE` or `COPYING` file may be kept alongside, for other tools and conventions, and the REUSE tool ignores it. [source: spec] ("License Files") Here `pyproject.toml` (`license-files`), the `Dockerfile` and GitHub's licence detection read `LICENSE`, so it stays.
- Licence files should not be edited or given comment headers. [source: faq] ("Should I put comment headers in my license files?", "Should I edit my license files?")
- `reuse download <SPDX-ID>` fetches a licence's text into `LICENSES/`. Releases before 6.3.0 download from a URL that has since changed, so `reuse download` does not work in them. [source: changelog] ("v6.3.0 - 2026-10-30") [observed: `uvx reuse download MIT CC-BY-SA-4.0`, reuse 6.3.0, 2026-12-16]

### How a file gets its licensing

- There are three ways: comment headers, `REUSE.toml`, or the deprecated DEP5. `REUSE.toml` and DEP5 must not be used together. Comment headers are recommended. [source: spec] ("Licensing Information")
- A file that can hold comments declares its licensing in a comment header near the top. A file that cannot, such as JSON or a binary, uses either a `.license` file beside it with the same name plus `.license`, or `REUSE.toml`. [source: spec] ("Comment headers") [source: faq] (on JSON and other files without comments: "license files globally using the REUSE.toml file")
- `reuse lint` reads this repository's existing two-line headers in Python, TypeScript, JavaScript, Svelte, YAML, TOML, shell, HTML, `Makefile`, `Dockerfile` and the ignore files. [observed: `uvx reuse lint --json` before any change, 2026-12-16: every file of those types that carried the header had both its copyright and its licence found]
- `REUSE.toml` (version 1) holds `[[annotations]]` tables. Each has `path` (a string or list of strings, where `*` matches within a directory and `**` across directories), and `SPDX-FileCopyrightText` and `SPDX-License-Identifier` (each a string or list). A path must stay inside the directory of its `REUSE.toml`. A path that matches no Covered File is ignored. [source: spec] ("REUSE.toml")
- When several tables in one `REUSE.toml` match a file, only the last one applies. [source: spec] ("REUSE.toml")
- `precedence` decides between a table and what is in the file:
  - `closest` (the default) uses the file's own header when it has one and the table otherwise, separately for the copyright and the licence;
  - `aggregate` uses both;
  - `override` uses the table only and ignores the file's own information.

  [source: spec] ("REUSE.toml", `precedence`)
- Text that quotes the header tags without stating the file's licensing, such as documentation, should sit between `REUSE-IgnoreStart` and `REUSE-IgnoreEnd` comments. Otherwise the tool reads it as the file's licensing. [source: spec] ("Ignore block") [observed: without either, `AGENTS.md`'s prose about the header gave it a copyright notice made of the rest of the sentence. `openssf-best-practices-criteria.md`'s quoted criterion gave an invalid SPDX expression. 2026-12-16] With `override` on a table, the tool takes that table's information for the file instead. [observed: both files then resolved to the table's values, `reuse lint --json`, 2026-12-16]

### What `reuse lint` checks

- `reuse lint` checks against specification 3.3, for: unrecognised licences, deprecated licences, licence files without an extension, licences used but missing from `LICENSES/`, licences in `LICENSES/` that nothing uses, read errors, and whether every file has valid copyright and licensing information. It exits non-zero when any check fails. [source: lint-help] [observed: exit 1 on a new `client/src/probe.ts` without a header, which it reports as `no license identifier` and `no copyright notice`; `reuse lint --lines`, 2026-12-16]
- It does not check that the licence is MIT, who the copyright holder is, or that the header is the file's first lines. It checks only that the information exists and is valid. [source: lint-help] (the list of checks names none of these) Ruff's `CPY001`, with `notice-rgx` in `pyproject.toml`, checks the exact header on Python files and stays alongside.
- `REUSE.toml` can make the check pass for files that never get a header. A broad glob, such as `**` or a whole source directory, would let a new header-less file pass. [source: spec] ("REUSE.toml", `path`) That is why this repository's `REUSE.toml` lists explicit paths and one glob per file type.

### The tool

- reuse 6.3.0 was released on 2026-10-30. [source: changelog] It implements specification 3.3. [source: lint-help]
- It needs Python 3.10 or later. It can be installed with `pipx` or `pip`, as a Docker image, or as a pre-commit hook. [source: readme] ("Requirements", "Install and run via pipx", "Run in Docker", "Run as pre-commit hook") Running it with `uvx reuse` and declaring it as a uv development dependency both work. [observed: `uvx reuse --version` printed `reuse, version 6.3.0`, 2026-12-16]
- The tool's own code is under GPL-3.0-or-later. [source: readme] ("Licensing") Running it as a development or CI tool does not change this repository's licence; nothing of it is distributed with the project. [unverified] This is a reading of the GPL's distribution terms, not legal advice.

### Fit for this repository

- REUSE covers both languages: the client's `.ts`, `.js` and `.svelte` files and the server's `.py` files are read through their comment headers. It covers the files that cannot hold comments (`package.json`, `package-lock.json`, `uv.lock`, the other JSON files, `.python-version`, `client/.node-version`) through `REUSE.toml`. Generated output is either ignored by git, and so not covered, or tracked and given its header by the generator. [observed: as above, 2026-12-16]
- Markdown is a Covered File like any other. [source: spec] ("Covered and ignored Files") Skill files and these reference pages must open with their YAML frontmatter, and several pages quote the header tags as prose. So `REUSE.toml` gives every Markdown file its licensing with `override`. `CODE_OF_CONDUCT.md`, the Contributor Covenant 3.0, gets its own later table under CC-BY-SA-4.0, the licence its Attribution section names. The copyright holder recorded there is the Covenant's steward, the Organization for Ethical Source. [unverified] The Covenant's own repository would confirm whose copyright notice to use.
