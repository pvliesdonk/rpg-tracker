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

## Left out

<!--
Every item this change leaves out (a review finding, a follow-up, a known
gap), each with the number of the issue that tracks it, filed in the
milestone it belongs to before this pull request was opened. An item without
an issue number counts as skipped. Write "Nothing." when nothing is left out.
-->

- The item: #N

## Seen failing

<!--
Only when this change adds or changes a gate or a check: for each, the
throwaway change that tripped it and the output it failed with. Delete the
section otherwise.
-->

## Checked

<!--
Keep the lines that hold and say why for any that does not.
-->

- `make check` passes on the last commit pushed, and every commit is signed off.
- `docs/design/` agrees with the change, in this pull request.
- Every `.svelte` file changed passes the Svelte plugin's `svelte-autofixer`.
