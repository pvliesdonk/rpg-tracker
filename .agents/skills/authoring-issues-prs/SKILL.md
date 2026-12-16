---
name: authoring-issues-prs
description: >-
  Use when filing a bug, opening or creating a GitHub issue, drafting a
  ticket, writing up a finding or review observation worth
  tracking, sizing a change before coding, or opening a pull request for
  this repository. Routes the change first (CONTRIBUTING.md's "Where to
  send fixes"), picks the right issue form, sizes the change to one
  PR, places each issue in its milestone, and applies CONTRIBUTING.md
  before anything is posted.
---

<!-- Project-specific additions go inside the DOMAIN-AUTHORING block at the end. -->

# Authoring issues and pull requests

`CONTRIBUTING.md` holds the issue rules, the agent-post footer and the
routing; `AGENTS.md` and `.github/PULL_REQUEST_TEMPLATE.md` hold
the PR rules. This skill adds the order of operations, the sizing
procedure behind the limits `AGENTS.md` sets, and the API steps issue forms
cannot perform; it states none of the other rules itself.

## Procedure

### 1. Read CONTRIBUTING.md — now, not from memory

Read `CONTRIBUTING.md` (repository root) before drafting a single sentence,
even if you believe you remember it:

- "Observation, not work order" and "The uncertainty rule" — issue voice
  and the `[verified: how]` / `[unverified]` markers.
- "One issue, one observed problem" and the "Remove before posting" table —
  run your draft through the table before submitting.
- "Pull requests" — which `AGENTS.md` sections and template govern a PR,
  and the merge style.
- "Where to send fixes" — the routing walked in step 2.
- "Agent-authored posts" — the footer every post ends with, and how to
  read earlier posts under the account holder's name (step 8).

Where this skill and `CONTRIBUTING.md` disagree, the file wins.

### 2. Route before writing

Decide the repo before writing: ask **which file a fix would change**, and
look that file up in `CONTRIBUTING.md`'s "Where to send fixes". When it is
unclear, file where you think it belongs and say so in the issue with an
`[unverified]` marker.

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
| A request for a private channel, about a security finding or a conduct matter; the issue says nothing about the matter | `private-contact-request.yml` |

When filing via API/CLI rather than the web form, mirror the chosen form's
section headings and apply its labels (`bug`, `feature`, `decay`,
`question`, `research`, `contact`) so the issue is indistinguishable from a form-filed one.

### 5. Size the change before coding

Estimate the pull request from the plan, before the first edit; a line
count arrives only after the author's focus has been spent, and a diff
split after the fact keeps the defects that grew in it. Two questions,
answered in this order, with different remedies:

- **One feature per issue.** Start only from an issue labelled `ready`.
  If the issue holds more than one feature (a frontend and a backend),
  stop implementing: it goes back to its milestone's refinement (the
  `roadmapping` skill). File each new issue through steps 1–4 as a task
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

### 6. Place the issue in its milestone

Issue forms cannot assign milestones or dependencies. A milestone is an
epic; the `roadmapping` skill charts it with its refinement issue. After
the issue is filed, assign the milestone it serves and record each issue
it waits on as a dependency:

```bash
repo=OWNER/REPO        # the repo decided in step 2
gh issue edit N --repo "$repo" --milestone "<milestone title>"
gh issue edit N --repo "$repo" --add-blocked-by M
```

Never track an issue's order or its parts as a markdown task list in an
issue body: the milestone and the dependencies are where GitHub holds them.

### 7. Pull requests

Open the PR in the same repo as its issue (step 2), then follow
`CONTRIBUTING.md`'s "Pull requests" section: pass the gates and run the
`self-reviewing` skill first, and fill every section of the PR template.

### 8. Identify yourself on every post

`CONTRIBUTING.md`'s "Agent-authored posts" section is the rule; apply it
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
