---
name: authoring-issues-prs
description: >-
  Use when filing a bug, opening or creating a GitHub issue, drafting an
  epic or ticket, writing up a finding or review observation worth
  tracking, sizing a change before coding, or opening a pull request for
  this repository. Picks the right issue form, sizes the change to one PR,
  places the issue in its milestone, and applies the issue and PR rules
  before anything is posted.
---

<!-- Project-specific additions go inside the DOMAIN-AUTHORING block at the end. -->

# Authoring issues and pull requests

The `writing-issues` skill (github-issues plugin) holds the issue rules
until `CONTRIBUTING.md` does (#34); `AGENTS.md` holds the agent-post footer,
and `AGENTS.md` and `.github/PULL_REQUEST_TEMPLATE.md` hold the PR rules. This skill adds the order of operations, the sizing
procedure behind the limits `AGENTS.md` sets, and the API steps issue forms
cannot perform; it states none of the other rules itself.

## Procedure

### 1. Load the issue rules — now, not from memory

Load the `writing-issues` skill before drafting a single sentence, even if
you believe you remember it:

- "Observation, not work order" and the "Uncertainty Rule" — issue voice
  and the `[verified: how]` / `[unverified]` markers.
- "One Issue, One Observed Problem" and its "Remove Before Posting" table —
  run your draft through the table before submitting.

Then read `AGENTS.md`'s "PR Discipline" and "GitHub Review Types": which
sections and template govern a PR, the merge style, and the footer every
post ends with (step 8).

Where this skill and those files disagree, the files win.

### 2. Route before writing

This repository tracks no template and no shared library: every fix lands
here. When a fix belongs to a tool or plugin this repository uses, say so
in the issue with an `[unverified]` marker.

### 3. Search for duplicates

Search the target repo's issues — open **and** closed — before filing:

```bash
gh issue list --repo OWNER/REPO --state all --search "<key terms>"
```

Match on the observation, not the wording. If the problem is already on
file, comment on the existing issue rather than opening a twin; if a closed
issue shows it regressed, say that in the new issue and link it.

### 4. Pick the form

Forms live in `.github/ISSUE_TEMPLATE/` of the target repo:

| You have | Form |
|----------|------|
| Something not working as expected | `bug-report.yml` |
| A capability that's missing | `feature-request.yml` |
| A consequential unknown to answer within an agreed appetite | `research.yml` |
| Structural decay worth refactoring later | `decay.yml` |
| A question or support request | `question.yml` |

When filing via API/CLI rather than the web form, mirror the chosen form's
section headings and apply its labels (`bug`, `feature`, `decay`,
`question`, `research`) so the issue is indistinguishable from a form-filed one.

For features, assess the surface-impact answer against the last stable
release, or against `main` while there is none. Keep uncertainty visible.

### 5. Size the change before coding

Estimate the pull request from the plan, before the first edit; a line
count arrives only after the author's focus has been spent, and a diff
split after the fact keeps the defects that grew in it. The limits are
`AGENTS.md`'s ("PR Discipline"); this step is how to apply them.

- **One behaviour.** Write the PR title now, as a conventional commit. If
  it needs `and`, or a refactoring rides with a behaviour change, that is
  two PRs; a local rename inside the change may stay. A new API endpoint
  and its generated client are one behaviour.
- **At most five source files.** Count the files whose logic the plan
  changes: code, scripts, workflows, config, and instruction files such as
  `AGENTS.md` and a `SKILL.md`. Leave out tests, docs pages, reference
  pages, generated files, lockfiles, and a file that only gains a pointer
  to the change (a skills-list line, a cross-reference). One mechanical
  edit repeated at every site (a rename, a signature update at each
  caller) counts as one file. A sixth file for one behaviour means the
  behaviour is bigger than one PR.
- **Past either limit**, split the work into issues in its milestone
  (step 6), each passing both tests, stacked when one depends on another.
- **One PR at a time.** Run the `self-reviewing` skill on the current PR
  and push it before starting the next; a stacked child branches from the pushed one. The
  `stacking-prs` skill runs a stack.
- **The line count is the backstop.** Count the changed lines in the files
  the file test counts, so tests, docs and reference pages stay out of it.
  Past 400, check the diff against the one-behaviour test and say in the
  PR body why it still passes; a single new module with its tests often
  does. Past 1,000, stop: re-plan the issue into children that pass the
  tests above and implement each on a fresh branch in a fresh session.
  Carving the existing diff into pieces keeps the problems that grew in
  it.

The numbers and their sources: a reference page not written yet (#70).

### 6. Place the issue in its milestone

Here a milestone is the epic (`docs/design/roadmap.md`, "Where things
live"). Issue forms cannot assign milestones; after filing, assign the
issue to the milestone it belongs to:

```bash
gh issue edit NUMBER --milestone "MILESTONE TITLE"
```

Each milestone has one refinement issue (label `refinement`). Order between
issues is recorded as GitHub issue dependencies, never as a markdown task
list. The `roadmapping` skill defines milestones, refinement and order.

### 7. Pull requests

Follow `AGENTS.md`'s "PR Discipline" and "Hard PR Acceptance Gates": pass
the gates and run the `self-reviewing` skill first, and fill every section
of the PR template. A PR in a stack takes the branch below as its base
(the `stacking-prs` skill).

### 8. Identify yourself on every post

`AGENTS.md`'s "GitHub Review Types" section is the rule; apply it
to every post this skill produces, not only bodies: the issue or PR body,
each comment on an issue or PR, and each review summary or inline reply.
End the post with the footer that section shows, verbatim in its fixed
`Agent-authored:` opening, naming the agent product you actually are and
its URL; never attribute a post to another agent. Write as a proposer, and
read earlier posts under the account holder's name as possibly your own
earlier output before treating them as a decision.

<!-- DOMAIN-AUTHORING-START -->
<!-- Project-specific authoring conventions (extra labels, forms, routing
     notes) go here. -->
<!-- DOMAIN-AUTHORING-END -->
