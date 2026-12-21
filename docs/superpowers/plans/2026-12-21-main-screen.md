# The main screen (#337): plan

Status: agent-authored, 21 December 2026. Issue [#337](https://github.com/pvliesdonk/whatshisname/issues/337), milestone A look of its own. A stack of four pull requests (the `stacking-prs` skill), sized by the `authoring-issues-prs` skill: one behaviour and at most five source files each. `Refs #337` on the first three, `Closes #337` on the last.

Every section ends with the same task: pass the gates in `AGENTS.md`, run the `self-reviewing` skill against the PR's base, fix or justify every finding, push, and open the PR as a draft with `--base <base>`.

## 1. feat(client): show the sample campaign's first list at an address of its own

Done: [#364](https://github.com/pvliesdonk/whatshisname/pull/364).

Branch `feat/337-sample-list`, base `main`.

- `#/sample` (`client/src/routes/sample/+page.svelte`): the top bar with the campaign's name, a line saying the campaign is a sample, and the first list's rows. Not linked from the menu (the issue's agent's call).
- `client/src/lib/view/EntityList.svelte`: a list's rows, from `ListView`: the title (wrapping, an unbreakable word broken), the summary on one line, the latest session at the trailing edge; nothing for an empty summary or no session; a line for an empty list. Rows open nothing until #339, so they are not controls.
- `TopBar.svelte`: the menu becomes optional, so the sample's bar has no menu of the page's login.
- Text in `messages/en.json`; a type role class in `theme.css`.
- Tests: component tests for the rows' cases; the quality floor's `STATES` gains the sample's first list.
- Docs: `look.md` (Main screen), `architecture.md`.

## 2. feat(client): show the lists as tabs

Done: [#365](https://github.com/pvliesdonk/whatshisname/pull/365).

Branch `feat/337-list-tabs`, base `feat/337-sample-list`.

- m3-svelte's `VariableTabs` over the lists, the first selected; the selected tab's rows show.
- What the floor needs from it: the label shows keyboard focus when its hidden radio has it (theme); the floor's checks measure and look at the label of a radio hidden by opacity (`e2e/floor.ts`); under reduced motion the indicator's Web Animation is finished at once, held by a check right after a tab change.
- `STATES`: another list selected, the empty list.

## 3. feat(client): swipe between lists

Done: [#367](https://github.com/pvliesdonk/whatshisname/pull/367).

Branch `feat/337-swipe`, base `feat/337-list-tabs`.

- A reference page first (`researching-references`): CSS scroll snap, how a page learns which panel a swipe settled on (`scrollend` and its support), `inert`, and scrolling by script under reduced motion.
- The lists side by side in a scroll-snapped row; a swipe selects the tab, a tab scrolls to its list (at once under reduced motion); lists out of view are `inert`.

## 4. feat(client): put ＋ on the main screen

Done: [#368](https://github.com/pvliesdonk/whatshisname/pull/368).

Branch `feat/337-add-button`, base `feat/337-swipe`.

- m3-svelte's `FAB` at the bottom trailing corner, clear of the safe area's bottom inset; the last row scrolls clear of it. It opens the sheet with #338; until then it takes an `onadd` the sample page leaves empty.
- `viewport-fit=cover` stays with #296.
