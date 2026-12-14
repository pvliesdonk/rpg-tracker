---
name: authoring-issues-prs
description: >-
  Use when filing a bug, feature, research question, decay observation or
  question as a GitHub issue in this repository; when writing up a review
  finding or a follow-up that a change leaves out; when opening a pull
  request here; or when changing the repository's labels. Picks the issue
  form, places the issue in the roadmap (a milestone is an epic), fills the
  pull-request template, and keeps label changes behind the owner's
  approval.
---

# Authoring issues and pull requests

The rules live elsewhere, and this skill states none of them: `AGENTS.md`
(conventions, pull requests, deferred items), `CONTRIBUTING.md` (how to write
an issue, and the footer of every post an agent makes; it arrives with #34), the issue forms in
`.github/ISSUE_TEMPLATE/`, the pull-request template, and
`docs/design/roadmap.md` with the `roadmapping` plugin skill (how the roadmap
is kept). This skill gives the order of operations and the steps a form
cannot perform. Where it and one of those files disagree, the file wins.

## Issues

### 1. Read the rules now, not from memory

Read `CONTRIBUTING.md`'s sections on filing issues and on agent-authored
posts before drafting a sentence. The `github-issues:writing-issues` skill
applies the same voice: an issue records an observation, not a work order,
and marks every claim `[verified: how]` or `[unverified]`.

### 2. Search for duplicates

```bash
gh issue list --state all --search "<key terms>"
```

Match on the observation, not the wording. If it is on file, comment on that
issue instead. If a closed issue shows it came back, say so in the new one and
link it. An observation that an open feature's work must account for goes
into that issue's body, under a "Noted since" heading at the end (add the
heading if the issue has none), not into a new issue.

### 3. Pick the form

| You have | Form | Label |
|----------|------|-------|
| Something not working as expected | `bug-report.yml` | `bug` |
| A capability that is missing | `feature-request.yml` | `feature` |
| An unknown that changes what happens next, to answer within an appetite | `research.yml` | `research` |
| Structural decay that will compound | `decay.yml` | `decay` |
| A question | `question.yml` | `question` |

`gh issue create` bypasses the forms. When filing from the command line,
use the chosen form's section headings in the body and apply its label, so
that the issue reads as if the form had filed it.

There is no epic form: an epic is a milestone (step 4). A refinement issue
is created with its milestone, by the `roadmapping` skill.

### 4. Place it in the roadmap

The roadmap model is the `roadmapping` plugin's, recorded in
`docs/design/roadmap.md`:

- A milestone is an epic: an idea with an acceptance outcome and one
  refinement issue (label `refinement`). Issues are never grouped under a
  parent issue; the milestone groups them.
- A feature belongs to the milestone whose acceptance outcome it serves.
  File it there and leave it without `ready`: refinement decides when work
  may start, and only an issue marked `ready` may be built.
- A research issue carries an appetite, and blocks the issue that needs its
  answer, usually a milestone's refinement issue:
  `gh issue edit <blocked> --add-blocked-by <research>`.
- A bug, a decay observation or an item left out of a change goes into the
  milestone it belongs to (`AGENTS.md` asks this of a left-out item before the
  pull request opens, or before the next push for a finding raised on an
  open one).

```bash
gh issue create --milestone "<milestone title>" --label feature \
  --title "<title>" --body-file <body.md>
gh issue edit <N> --add-blocked-by <M>
```

Set no milestone due date, and do not mark an issue `ready` unless the owner
or a refinement has decided it is.

## Pull requests

1. Size the change before coding (below).
2. Branch from the latest `origin/main`. A pull request that builds on another
   open one, or edits the same lines as one, is a stack: follow `AGENTS.md`
   (`gh stack`).
3. Before the first push and every later one, run `make check` and the
   `self-reviewing` skill, which records the review the pre-push hook asks
   for.
4. Open the pull request as a draft from
   `.github/PULL_REQUEST_TEMPLATE.md`, deleting its comments. Fill every
   section, with two exceptions the template names: "Design" may stay empty
   for a small fix, and "Seen failing" is deleted when no gate or check
   changes. The title and the description become the squash commit on
   `main`, so they read as one.
5. File an issue for every item the change leaves out before opening it, and
   put the number beside the item in the template's section on what the
   change deliberately does not do.
6. Answer every review finding, from the self-review or on the pull
   request: fix it; track it in an issue listed as in step 5, filed before
   the next push once the pull request is open; or, when the code is right
   as it stands, write in that same section why it is not done. A finding
   passed over without a reason comes back in the next review.
7. For each gate or check the change adds, make a throwaway change that trips
   it, and record the output under "Seen failing".
8. When the checks are green, tell the owner as `AGENTS.md` describes.

### Size the change before coding

Estimate the pull request from the plan, before the first edit; a line
count arrives only after the author's focus has been spent, and a diff
split after the fact keeps the defects that grew in it. The limits are
`AGENTS.md`'s; this step is how to apply them.

- **One behaviour.** Write the pull request's title now, as a Conventional
  Commit subject. If it needs `and`, or a refactoring rides with a behaviour
  change, that is two pull requests; a local rename inside the change may
  stay. A new endpoint and its registration are one behaviour.
- **At most five source files.** Count the files whose logic the plan
  changes: code, scripts, workflows, config, and instruction files such as
  `AGENTS.md` and a `SKILL.md`. Leave out tests, docs pages, reference
  pages, generated files, lockfiles, and a file that only gains a pointer
  to the change (a skills-list line, a cross-reference). One mechanical
  edit repeated at every site (a rename, a signature update at each
  caller) counts as one file. A sixth file for one behaviour means the
  behaviour is bigger than one pull request.
- **Past either limit**, split the work into a stack of pull requests, one
  behaviour each, that each pass both tests (the `stacking-prs` skill). When
  a part needs its own issue, file it in the milestone (step 4 of "Issues").
- **One pull request at a time.** Run the `self-reviewing` skill on the
  current pull request and push it before starting the next; a stacked one
  is added on top of the pushed one with `gh stack add`.
- **The line count is the backstop.** Count the changed lines in the files
  the five-file test counts, so tests, docs pages, reference pages,
  generated files, lockfiles and pointer-only edits stay out.
  Past 400, check the diff against the one-behaviour test and say in the
  pull request's description why it still passes; a single new module with
  its tests often does. Past 1,000, stop: re-plan the work into pull
  requests that pass the tests above and implement each on a fresh branch
  in a fresh session. Carving the existing diff into pieces keeps the
  problems that grew in it.
- **A review round does not grow the pull request.** A finding that needs
  new machinery becomes an issue (`AGENTS.md`).

The sources of these numbers go into a pull-request size reference page,
which does not exist yet: #70 tracks it.

## Labels

The labels are kept in `.github/labels.toml`. GitHub does not read that file;
it is the record, and it changes only by pull request.

1. Change the file in a pull request, and list in its description every label
   that would be created, changed, renamed or deleted on GitHub.
2. Apply nothing before the owner approves that list. Then print the commands
   and run them:

   ```bash
   uv run python -m scripts.labels        # read the commands first
   uv run python -m scripts.labels | sh   # create or update every label in the file
   ```

   The commands create or update; they never rename or delete. A rename
   (`gh label edit <old> --name <new>`) or a deletion
   (`gh label delete <name> --yes`) is run by hand, once, as approved.

An issue form applies a label only if it exists on GitHub, and files the
issue without it otherwise. `tests/scripts/test_labels.py` fails when a form
names a label the file does not list. To sort existing issues into labels,
use the `github-issues:triaging-issues` skill.

## Every post

End every issue and comment you post with the footer from
`CONTRIBUTING.md`'s section on agent-authored posts, verbatim, and write as a
proposer. Until that file exists (#34), copy the footer from the end of
issue #33's body. A pull-request description ends with the attribution line your
agent's instructions give instead, because it becomes the commit message. A post under the owner's name may be an earlier
agent's: check it for the footer before treating it as the owner's decision.
Keep the text `@claude` out of every post unless you mean to call Claude
(`AGENTS.md`).
