<!--
This pull request is squash-merged: its title becomes the commit subject on
main and this description the commit message. So write the title as a
Conventional Commit subject (`feat: ...`, `fix: ...`, `docs: ...`), write the
description as a commit message, and delete every comment in this template.
Open the pull request as a draft; only the owner marks it ready and merges it.
-->

What changed and why, in a few sentences. Say what a reader of `main` in a
year needs to know that the diff does not show.

Closes #N

## What this pull request deliberately does not do

<!--
A change that says what it deliberately did not do is easier to trust than
one that appears to have found nothing. List every item this change leaves
out (a review finding, a follow-up, a known gap), each with the number of the
issue that tracks it, filed in the milestone it belongs to before this pull
request was opened. An item without an issue number counts as skipped.
A review finding you leave unfixed because the code is right as it stands
needs no issue: name it here and argue why, so that a second reviewer can
weigh the argument. A bare "justified" is no argument, and a finding the
argument does not settle stands. Write "Nothing." when nothing is left out.
-->

- The item: #N

## Design

<!--
The spec or design agreed for this change. Specs are committed under
docs/superpowers/specs/: link the one that governs the change and the
sections that apply, and put the decisions agreed outside it here, folded in
<details><summary>Agreed design</summary> ... </details> with blank lines
around the Markdown inside. A small fix may leave this section empty.
-->

## Seen failing

<!--
Only when this change adds or changes a gate or a check: for each, the
throwaway change that tripped it and the output it failed with. Delete the
section otherwise.
-->

## Local review

- [ ] The `self-reviewing` skill ran on the whole diff before this pull
      request was opened and before each later push, and every finding is
      fixed, tracked in an issue listed above, or argued above under
      "What this pull request deliberately does not do".

## Docs impact

<!--
Tick each document this change brought up to date, in this pull request, and
say why for any that did not need it.
-->

- [ ] `README.md`
- [ ] `docs/design/`
- [ ] `AGENTS.md`, `REVIEW.md` and the skills under `.agents/skills/`
- [ ] Docstrings and comments
- [ ] Decisions the spec explains but the code, `docs/design/` and
      `docs/decisions/` do not yet show, ported there; or why none needed it

**Code without matching docs is incomplete.**

## Checked

<!--
Keep the lines that hold and say why for any that does not.
-->

- An issue covered this change before the pull request was opened (no orphan
  pull requests, `AGENTS.md`; pure typo fixes and Renovate's updates are
  exempt).
- `make check` passes on the last commit pushed, and every commit is signed off.
- Every `.svelte` file changed passes the Svelte plugin's `svelte-autofixer`.
