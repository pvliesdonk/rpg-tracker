---
name: shipping-prs
description: >-
  Use when starting work on an issue, sizing a change before coding,
  opening a pull request, or marking one ready for review in this
  repository. Sizes the change to one PR and applies CONTRIBUTING.md
  before anything is posted.
---

# Shipping pull requests

`CONTRIBUTING.md` holds the agent-post footer; `AGENTS.md` and
`.github/PULL_REQUEST_TEMPLATE.md` hold the PR rules. This skill adds the
order of operations, the sizing procedure and its limits; it states none
of the other rules itself.

## Procedure

### 1. Read CONTRIBUTING.md — now, not from memory

Read `CONTRIBUTING.md` (repository root) before drafting a single sentence,
even if you believe you remember it:

- "Pull requests" — which `AGENTS.md` sections and template govern a PR,
  and the merge style.

Where this skill and `CONTRIBUTING.md` disagree, the file wins.

### 2. Size the change before coding

Estimate the pull request from the plan, before the first edit; a line
count arrives only after the author's focus has been spent, and a diff
split after the fact keeps the defects that grew in it. Two questions,
answered in this order, with different remedies:

- **One feature per issue.** Start only from an issue labelled `ready`.
  If the issue holds more than one feature (a frontend and a backend),
  stop implementing: it goes back to its milestone's refinement (the
  `refining` skill). File each new issue with the `filing-issues` skill as a task
  of its own; it starts without `ready` until refinement makes it so,
  and the session implements none of them. Never serve such an issue
  with several PRs, and never split it into issues for size alone.
- **One behaviour per PR.** Write the PR title now, as a conventional commit. If
  it needs `and`, or a refactoring rides with a behaviour change, that is
  two PRs; a local rename inside the change may stay. A new tool and its
  registration are one behaviour.
- **At most five source files.** Count the files whose logic the plan
  changes: code, scripts, workflows, config, and instruction files such as
  `AGENTS.md` and a `SKILL.md`. Leave out tests, docs pages, reference
  pages, generated files, lockfiles, and a file that only gains a pointer
  to the change (a skills-list line, a cross-reference). One mechanical
  edit repeated at every site (a rename, a signature update at each
  caller) counts as one file. A sixth file for one behaviour means the
  behaviour is bigger than one PR.
- **Past either limit**, plan several PRs for the same issue, each
  passing both tests: `Refs #N` on each, `Closes #N` on the last. Never
  ship the work of several issues in one PR.
- **One PR at a time.** Run the `self-reviewing` skill on the current PR
  and push it before starting the next; a stacked child branches from the pushed one. The
  `stacking-prs` skill runs a stack.
- **The line count is the backstop.** Count the changed lines in the files
  the file test counts, so tests, docs and reference pages stay out of it.
  Past 400, check the diff against the one-behaviour test and say in the
  PR body why it still passes; a single new module with its tests often
  does. Past 1,000, stop: re-plan the work into PRs that pass the
  tests above and implement each on a fresh branch in a fresh session.
  Carving the existing diff into pieces keeps the problems that grew in
  it.

The numbers and their sources: `docs/design/reference/pull-request-size.md`.

### 3. Pull requests

Open the PR in the same repo as its issue, then follow
`CONTRIBUTING.md`'s "Pull requests" section: pass the gates and run the
`self-reviewing` skill first, and fill every section of the PR template.

### 4. Identify yourself on every post

End every post this skill produces, comments and reviews included, with the
footer in `CONTRIBUTING.md`'s "Agent-authored posts" section, and follow
what that section says about writing and reading such posts.
