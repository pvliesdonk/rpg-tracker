# An entity's panel (#339)

#339 asks that a row on the sample campaign open the entity's panel full screen, that mentions in entries show in the accent, and that the panel pass the quality floor on a phone in both schemes. The panel is drawn on the owner's canvas (#309) and described in the capture flow's section 2 and the design page. It ships as a stack of pull requests on top of #338's (`stacking-prs`), each one behaviour. The reference page comes first: `docs/design/reference/sveltekit-hash-navigation.md`.

## 1. feat(client): show an entity's panel at its address

#372, branch `feat/339-panel`, base `feat/338-keyboard`. Refs #339.

- The reference page on the hash router.
- The panel (`EntityPanel.svelte`, with `entry.ts` for paragraphs): Back, Edit, More; the list's name, the title, the summary; the journal's entries with their session, writers, text and Correct; mentions in the accent, as text.
- The sample's page moves to `sample/[[entity]]/`: the panel over the main screen at `#/sample/<id>`; Back replaces the panel's history entry.
- Four type roles in the theme; floor states for the panel.

## 2. feat(client): open the panel from a row

#373, branch `feat/339-rows`, base `feat/339-panel`. Refs #339.

- Each row a link to its entity's panel; Back after a row goes back in the history, so the main screen is as it was left (its list, its scroll).
- Focus: the panel takes it as it opens; Back gives it to the row of the panel left.
- Floor: the rows as links, in every list state.

## 3. feat(client): add to tonight's entry from the panel

Branch `feat/339-bar`, base `feat/339-rows`. Closes #339.

- The bar at the bottom: a field "Add to Session N…" (`entrySession`) and send, kept above the on-screen keyboard (`visible.ts`); send clears the field and saves nothing yet.

## Waiting on the owner

- A mention as a link that opens its entity (capture flow, section 4): an inline link would be held to the floor's 44 px. Either the floor takes WCAG 2.5.8's exception for a target in a sentence, or mentions stay text until Capture at the table (#3). Asked on #372.
- With mentions as links, one panel opens another: what the second panel's Back does (back to the first, or to the main screen) is decided with them, with a test (#373's review).
