# Adding an entity: the sheet (#338)

#338 asks that ＋ open the sheet on the sample campaign as a bottom sheet whose fields stay visible above the on-screen keyboard on an iPhone and an Android phone, at the quality floor, with Add that only closes it. It ships as a stack of two pull requests on top of #337's (`stacking-prs`), each one behaviour. The reference page comes first: `docs/design/reference/on-screen-keyboard.md`.

## 1. feat(client): open the sheet from ＋

Branch `feat/338-sheet`, base `feat/337-add-button`. Refs #338. Done: [#370](https://github.com/pvliesdonk/whatshisname/pull/370).

- The reference page on the keyboard.
- The sheet as the project's own modal dialog (m3-svelte's `BottomSheet` cuts off a form and shrinks under a drag on a field): title (focused), list (the list in view), first entry, the session line, Cancel and Add, both closing it.
- `MainScreen`'s `onadd` gives the list in view; the sample's page opens the sheet.
- What the floor needs from it: a ring on a focused text field (theme); the floor's focus check stops at a modal dialog, its contrast check passes an empty field and measures a field's text and label against the field (`e2e/floor.ts`); states for the sheet, empty and filled in.

## 2. feat(client): keep the sheet above the on-screen keyboard

Branch `feat/338-keyboard`, base `feat/338-sheet`. Closes #338, with what waits for a phone said in the pull request. Done: [#371](https://github.com/pvliesdonk/whatshisname/pull/371).

- The sheet placed and sized from `visualViewport` (`height`, `offsetTop`), on its `resize` and `scroll`, so its fields and Add stay above the keyboard.
- Tests: a stubbed `visualViewport` for the placing code; in Chromium, a smaller visual viewport through page scale 2.
- Not provable in CI: the keyboard itself on an iPhone and an Android phone; those wait for the owner's phones and #336.
