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

<!--
No orphan pull requests: file the issue first (AGENTS.md). Write `Refs #N`
instead when this pull request does not complete the issue.
-->

## What this pull request deliberately does not do

<!--
Every item this change leaves out (a review finding, a follow-up, a known
gap), each with the number of the issue that tracks it, filed in the
milestone it belongs to before this pull request was opened. An item without
an issue number counts as skipped.

A review finding you hold to be wrong, because the code is right as it
stands, is no item left out: list it here with the argument for leaving the
code as it is. The argument closes nothing. The reviewer accepts it, or the
finding stands (AGENTS.md).

Write "Nothing." when this section has no item.
-->

- The item: #N

## Design

<!--
The spec or design agreed for this change: link it under
docs/superpowers/specs/, or fold a short one in
<details><summary>Agreed design</summary> ... </details>, with blank lines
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
      fixed, tracked in an issue listed above, or argued above for the
      reviewer to accept.

## Docs impact

<!--
Tick each line, and say beside it what changed or that nothing needed to.
-->

- [ ] `README.md`
- [ ] `docs/design/`
- [ ] `docs/decisions/` and the other pages under `docs/`
- [ ] `AGENTS.md`, `REVIEW.md` and the skills under `.agents/skills/`
- [ ] Docstrings and comments
- [ ] Decisions the spec explains that neither the code nor `docs/` shows
      now, ported to `docs/design/` or `docs/decisions/`, or why none needed
      porting

**Code without matching docs is incomplete.**

## Checked

<!--
Keep the lines that hold and say why for any that does not.
-->

- An issue filed before this pull request covers it (`AGENTS.md`: no orphan pull requests).
- `make check` passes on the last commit pushed, and every commit is signed off.
- Every `.svelte` file changed passes the Svelte plugin's `svelte-autofixer`.
