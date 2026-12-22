---
name: filing-issues
description: >-
  Use when filing a bug, opening or creating a GitHub issue, drafting a
  ticket, or writing up a finding or review observation worth tracking for
  this repository. Routes the change first (CONTRIBUTING.md's "Where to
  send fixes"), picks the right issue form, places each issue in its
  milestone, and applies CONTRIBUTING.md before anything is posted.
---

# Filing issues

`CONTRIBUTING.md` holds the issue rules, the agent-post footer and the
routing. This skill adds the order of operations and the API steps issue
forms cannot perform; it states none of the other rules itself.

## Procedure

### 1. Read CONTRIBUTING.md — now, not from memory

Read `CONTRIBUTING.md` (repository root) before drafting a single sentence,
even if you believe you remember it:

- "Observation, not work order" and "The uncertainty rule" — issue voice
  and the `[verified: how]` / `[unverified]` markers.
- "One issue, one observed problem" and the "Remove before posting" table —
  run your draft through the table before submitting.
- "Where to send fixes" — the routing walked in step 2.
- "Agent-authored posts" — the footer every post ends with, and how to
  read earlier posts under the account holder's name (step 6).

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

A milestone's refinement issue has no form: label it `refinement` and write
the body the `roadmapping` skill's "The refinement issue" describes.

### 5. Place the issue in its milestone

Issue forms cannot assign milestones or dependencies. A milestone is an
epic; the `roadmapping` skill charts it with its refinement issue. After
the issue is filed, assign the milestone whose acceptance it serves, if there
is one, and record each issue it waits on as a dependency:

```bash
repo=OWNER/REPO        # the repo decided in step 2
gh issue edit N --repo "$repo" --milestone "<milestone title>"
gh issue edit N --repo "$repo" --add-blocked-by M
```

Where `gh issue` is refused, as in a cloud agent session, or does not know
the flag, use the REST API.
It takes the milestone's number, and the blocking issue's `id`, which is not
its number:

```bash
gh api "repos/$repo/milestones" --jq '.[] | "\(.number) \(.title)"'
gh api -X PATCH "repos/$repo/issues/N" -F milestone=MILESTONE_NUMBER
gh api "repos/$repo/issues/N/dependencies/blocked_by" \
  -F issue_id="$(gh api "repos/$repo/issues/M" --jq .id)"
```

Never track an issue's order or its parts as a markdown task list in an
issue body: the milestone and the dependencies are where GitHub holds them.

File the issue without `ready`, with its open questions in the body. When it
is simple to refine now, continue with the `refining` skill, which applies the
label.

### 6. Identify yourself on every post

End every post this skill produces, comments and reviews included, with the
footer in `CONTRIBUTING.md`'s "Agent-authored posts" section, and follow
what that section says about writing and reading such posts.
