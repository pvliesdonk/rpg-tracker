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
  pull request opens).

```bash
gh issue create --milestone "<milestone title>" --label feature \
  --title "<title>" --body-file <body.md>
gh issue edit <N> --add-blocked-by <M>
```

Set no milestone due date, and do not mark an issue `ready` unless the owner
or a refinement has decided it is.

## Pull requests

1. Branch from the latest `origin/main`. A pull request that builds on another
   open one is a stack: follow `AGENTS.md` (`gh stack`).
2. Before the first push and every later one, run `make check` and the
   `self-reviewing` skill, which records the review the pre-push hook asks
   for.
3. Open the pull request as a draft and fill every section of
   `.github/PULL_REQUEST_TEMPLATE.md`, deleting its comments. The title and
   the description become the squash commit on `main`, so they read as one.
4. File an issue for every item the change leaves out before opening it, and
   put the number beside the item under "Left out".
5. For each gate or check the change adds, make a throwaway change that trips
   it, and record the output under "Seen failing".
6. When the checks are green, tell the owner as `AGENTS.md` describes.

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
