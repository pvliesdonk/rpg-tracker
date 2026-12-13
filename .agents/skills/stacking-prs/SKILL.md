---
name: stacking-prs
description: >-
  Use when work ships as several dependent pull requests that reach main one
  by one: when asked to build stacked pull requests or a stack, when a change
  builds on another open pull request, when a change splits into more than
  one pull request, or when pull requests open at the same time edit the same
  lines (such as needs: of ci-success in ci.yml), even with independent
  behaviours. Sets the plan's shape, the self-review between layers, and
  the restack after a squash merge; the gh-stack skill gives the commands.
---

# Stacking pull requests

A stack is a chain of dependent pull requests, each based on the branch of the
one below it, that reach `main` one by one. Pull requests open at the same
time that edit the same lines go in one stack too, even when their behaviours
are independent: otherwise each merge leaves the others conflicting.
`AGENTS.md` says how a stack is made here: with `gh stack`, never by
branching one pull request off another by hand. The `gh-stack` skill gives
its commands and the flags that keep them non-interactive; this skill adds
the order of work around them.

## 1. Plan the stack before the first edit

- Write the plan with one section per pull request, bottom first. Head each
  with the title, the branch, and the base: `main` for the bottom one, the
  branch below for every other.
- Size each pull request with the `authoring-issues-prs` skill, "Size the
  change before coding".
- End every section with this task: run `make check`, run the
  `self-reviewing` skill against the section's base and record its review,
  then push.
- Mark a section done once its branch is pushed. After a compaction, read the
  plan again and resume at the first section not done.

## 2. Build one layer at a time

- Start the stack with `gh stack init --base main <lower> <upper>`; a branch
  that already exists, such as another agent's open pull request, is adopted
  as it is. Add a layer with `gh stack add <branch>`. Never push, rebase or
  sync a layer you do not own: leave that to its owner.
- Run the `self-reviewing` skill on each layer against its own base, and
  record it with that layer checked out. One review over the whole stack is
  not a review of any layer in it.
- Push with `gh stack submit --auto` (or `gh stack push` once the pull
  requests exist). The pre-push hook checks the tip of every branch the push
  sends, so each layer needs its own record.
- `gh stack submit --auto` titles each pull request from its commits. Set the
  title and description afterwards with `gh pr edit`, as `AGENTS.md` asks of
  every pull request: they become the squash commit on `main`.
- Write `Stacked on #<pull request below>` in each description. Close each
  issue from the pull request that completes it, and write `Refs #<issue>` in
  the ones before it.

## 3. Change a lower layer, or restack

A rebase gives every layer above it new commits, and a record is kept per
commit. So restack without pushing, review, then push:

1. Make the change on the layer it belongs to (`gh stack checkout <branch>`),
   commit, and run `gh stack rebase --upstack`. After a lower pull request is
   squash-merged, run `gh stack rebase` instead: it replays the remaining
   layers onto `main` without the merged one.
2. Run the `self-reviewing` skill on each rebased layer, against its base,
   and record it. When the rebase changed nothing in a layer's diff, its
   review says so, and its report is short.
3. Push with `gh stack push`, then run `gh stack sync`, which `AGENTS.md` asks
   for after a lower pull request merges: with the layers already rebased and
   recorded, its push passes. `gh stack sync` on its own rebases and pushes
   in one step, and the hook refuses that push until the new commits have
   their records.

## 4. Merge

Only the owner merges. Tell the owner the order: bottom first. After the
bottom one lands, restack (step 3) before the next one is merged.
