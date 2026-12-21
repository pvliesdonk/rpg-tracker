# The look

The client's look is Material 3, built on m3-svelte ([decision 0008](../decisions/0008-material-look.md)). [The design page](../superpowers/specs/2026-12-20-notebook-look-design.md) is the plan for all of it. This page describes what is built: the theme, which every page loads. Built for [#333](https://github.com/pvliesdonk/whatshisname/issues/333), milestone A look of its own.

## Colours

One seed colour gives every colour: copper, `#A0522D` (design page, section 6).

- `client/scripts/generate-theme.ts` holds the seed (`SEED`). `npm run theme`, run in `client/`, writes `client/src/lib/theme/colours.css` from it. The stylesheet is committed and never edited by hand: to change the accent, change the seed and regenerate it. The ground, `--m3c-surface`, takes a tint from the seed, so its two values are also set by hand in `src/app.html`'s `theme-color` (which `tests/theme-color.test.ts` holds to the stylesheet) and in `e2e/look.spec.ts`. Prettier skips the stylesheet.
- The stylesheet sets `color-scheme: light dark` on `:root`. It holds every `--m3c-*` property that m3-svelte's components read, each as a `light-dark()` pair inside `@layer tokens`, so it follows the device's light or dark setting.
- The colours come from `genCSS` in m3-svelte's `etc/colors` and from `@ktibow/material-color-utilities-nightly`, the fork of Material Color Utilities that m3-svelte builds on. The scheme is tonal spot at contrast level 0, by the 2021 colour specification. That gives exactly the values in the design page's section 6 table. The 2025 specification, which m3-svelte's documentation uses in its example, gives other values, lower in contrast for text on surfaces. So section 8's rule (the generator wins over the table) changed nothing.
- The dim, bright and fixed roles are left out. Of what m3-svelte ships, only its Tailwind styles read them, and the client does not use those.

Two tests hold the colours:

- `client/tests/scripts/generate-theme.test.ts` fails when the committed stylesheet differs from what the seed gives.
- `client/src/lib/theme/contrast.test.ts` measures, in the stylesheet that ships, every text colour against every ground the design page draws it on, in light and in dark, and fails below WCAG's AA level for text, 4.5:1. The pairs are on-primary, on-primary-container and on-secondary-container on their containers; on-surface and on-surface-variant on the surface and its low, default and highest containers; primary on the surface and its low and default containers; and on-tertiary-container on tertiary-container, which m3-svelte's recommended styles use for selected text.

## The theme

`client/src/lib/theme/theme.css` is the look. The root layout (`src/routes/+layout.svelte`) imports it once, so every page has it. It holds, in order:

- m3-svelte's own styles (`etc/styles.css`, `etc/recommended-styles.css`) and the colours above. m3-svelte's shapes, elevation, motion and type scale stay at their defaults. So does its keyboard focus, an outline on `:focus-visible`.
- `--m3-density`, the function m3-svelte writes its component sizes through, returning the size plus 0.25rem. A button measures 44 px and a text field 60 px, against Material's 40 and 56 (design page, section 5).
- `--m3-font`, the phone's own typeface: `system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif` (design page, section 7). The theme sets no font file, and none ships.
- The page's ground and text on `:root`: `--m3c-surface` behind `--m3c-on-surface`, in Material's body large type (16 px).
- `body` without the browser's margin, so the bar and the screens reach the window's edges.
- Material's type roles as classes for the project's own components (`type-title-large`, `type-body-medium`, `type-label-medium`). `svelte-check` does not know `@apply`, so a component cannot apply a role in its own style.
- One rule widening every icon-only button (`icon-full`) to at least 44 px (`min-width: 2.75rem`). m3-svelte writes its width as `2.5rem`, not through `--m3-density`. Like the chips' rule below, this reaches into the library's markup.
- One rule raising every chip to at least 44 px (`min-height: 2.75rem`). m3-svelte writes a chip's height as `2rem`, not through `--m3-density`. The rule picks the chips out by their variant classes (`input`, `assist`, `general`), which reaches into the library's markup and can break when it changes. No page shows a chip yet.
- Under `prefers-reduced-motion: reduce`, one rule that makes every CSS transition and animation take no time (durations and delays of `0s`, one iteration), and scrolling jump rather than glide. An animation still leaves its end state. That matters because m3-svelte draws keyboard focus as an animation, `focus-outward`, a 3 px ring in `--m3c-secondary` that `fill-mode: forwards` keeps; stopping animations outright (`animation: none`, as this rule did until [#335](https://github.com/pvliesdonk/whatshisname/issues/335)) left a focused control with no ring. m3-svelte itself stops only its ripple. A Web Animation started by script, such as the indicator of `VariableTabs`, is not reached; the quality floor's motion check fails one.

`vite.config.ts` adds two things m3-svelte needs. `vite-plugin-functions-mixins` turns `@function` and `@apply` into plain CSS at build time. `build.cssTarget: "esnext"` keeps the minifier from rewriting `light-dark()`.

`src/app.html` sets `color-scheme: light dark` before the stylesheet loads, and gives the browser's own bar the theme's ground. That is two `theme-color` values, `#fff8f6` for light and `#1a110e` for dark, chosen by `media`. `client/tests/theme-color.test.ts` fails when they differ from `--m3c-surface`. The app offers no light or dark setting of its own (design page, section 8).

Log in again, in the layout's notice that a login has ended, is a filled m3-svelte `Button`: a link that loads the page afresh.

`client/e2e/look.spec.ts` checks in Chromium that, in light and in dark, the page's ground is `--m3c-surface` and its typeface starts with `system-ui`.

## Top bar

`client/src/lib/view/TopBar.svelte` is the app's top bar (design page, section 9), built for [#334](https://github.com/pvliesdonk/whatshisname/issues/334). The front page renders it and fills its menu:

- The title is the page's one heading (`h1`), in Material's title large. Until Capture at the table brings campaigns, it is the notebook's name; the campaign's name and the session button come with [#3](https://github.com/pvliesdonk/whatshisname/issues/3).
- A caller that gives the bar no menu gets a bar with its title only, as the sample's address does (Main screen).
- At the trailing edge, an icon-only m3-svelte `Button` ("Menu", from the message catalogue) opens the menu. It is 44 px each way.
- The menu is a `popover="auto"` placed right after the button, which points at it with `popovertarget` ([reference](reference/popover-menu.md)). The browser closes it on Escape, on a tap outside and on the button, and draws it in the top layer, under the bar at its trailing edge. Inside is m3-svelte's `Menu` box. The component gives the menu's id to its content, so a control in it can close it.
- The page's menu holds who is logged in, the server's version, and Log out, the three things the page showed before. Log out is a text button that closes the menu as it logs out (`popovertargetaction="hide"`). What logging out says, an alert, shows in the page, not in the menu, so it is seen once the menu has closed.
- The name and the version keep their polite live region and status. While the menu is closed they are out of the accessibility tree, so what they say is reached by opening the menu ([reference](reference/popover-menu.md), What a hidden popover hides).

`client/e2e/top-bar.spec.ts` checks in Chromium that the menu opens and holds the three, that Escape closes it and gives focus back to its button, that a tap outside closes it, and that choosing Log out closes it while its alert shows. `client/src/lib/view/TopBar.svelte.test.ts` checks the heading, the button's name and target, and the id given to the menu's content.

## Main screen

The main screen (design page, section 9; capture flow, section 2) is built on the sample campaign ([#332](https://github.com/pvliesdonk/whatshisname/issues/332)) for [#337](https://github.com/pvliesdonk/whatshisname/issues/337), in steps; the plan is `docs/superpowers/plans/2026-12-21-main-screen.md`. Its parts take their data as input (`ListView`, `src/lib/view/types.ts`), so Capture at the table ([#3](https://github.com/pvliesdonk/whatshisname/issues/3)) connects them to the API without redesigning them.

- **Where it is.** At `#/sample` (`src/routes/sample/+page.svelte`), the only place that reads the sample. Nothing links to it, and a line under the bar says the campaign is a sample and nothing is saved, so it can be tried on the group's phones (agent's call, open to the owner). The page goes when Capture at the table gives the screens real data.
- **The bar** shows the campaign's name and no menu: the menu's content is the front page's, from its own load. The session button comes with [#340](https://github.com/pvliesdonk/whatshisname/issues/340).
- **A list's rows** (`src/lib/view/EntityList.svelte`): a list named by the list's name, each row with the entity's title, the latest session at the trailing edge ("Session 3"), and the summary under them on one line, cut with an ellipsis. A long title wraps, and a word too long for the row breaks (`overflow-wrap: anywhere`), so nothing is wider than the screen. A row with no summary or no session shows neither. A list with no entities says "Nothing in Loot yet." The rows are in the list's order, as given; nothing sorts them. The markup is the project's own, not m3-svelte's `ListItem`, whose rows have a fixed height and take only text.
- **Rows open nothing yet.** They are not controls until the panel comes with [#339](https://github.com/pvliesdonk/whatshisname/issues/339), so no row is a button that does nothing.
- **The lists are tabs** (`src/lib/view/MainScreen.svelte`): m3-svelte's `VariableTabs`, one tab per list in the campaign's order, scrolling sideways when they do not fit, and under them the rows of the list whose tab is chosen. The screen opens on the first list. Its state is only which list is chosen; it takes the lists as input.
- **The tabs under reduced motion.** `VariableTabs` moves its indicator by script, which the theme's reduced-motion rule does not reach. `src/lib/view/still.ts` wraps the tabs and, when a tab changes while the device asks for reduced motion, takes every animation under it straight to its end. It listens for `change`: Svelte runs the library's `oninput` at the document's root, after a listener on the tabs for `input` ([reference](reference/cross-platform-look.md), m3-svelte).
- **A tab's keyboard focus.** A tab is a radio button drawn transparent behind its label, and the label shows focus only as a change of colour. The theme gives it the ring m3-svelte draws inside its list items (`--m3-focused-inward`); the rule reaches into the library's markup.
- **A sixth list** would have no indicator: m3-svelte places the first five only (design page, section 5). The sample has five.
- **Swiping between lists and ＋** follow, each in a pull request of its own.

`client/src/lib/view/EntityList.svelte.test.ts` checks the rows' order and content, and the empty list. `client/src/lib/view/MainScreen.svelte.test.ts` checks the tabs' names and order, that the first list shows, and that choosing a tab shows its list; `client/src/lib/view/still.test.ts` checks that animations end at once under reduced motion only, and no longer once the tabs go. `client/src/routes/sample/page.svelte.test.ts` checks that the page is headed by the campaign's name, says it is a sample and shows the first list. `client/e2e/sample.spec.ts` checks in Chromium that the address reaches the page, that a tab shows its list and, under reduced motion, nothing moves right after the change, and that a long title wraps while a long summary keeps to one line, with nothing wider than the screen. The quality floor holds the sample's first list, its second and its empty list in light and dark.

## The quality floor

The milestone's acceptance asks for 44 px touch targets, 16 px inputs, visible keyboard focus, reduced motion respected and WCAG AA contrast, in light and in dark. The browser tests check each part on everything the client shows, at phone width (Pixel 7) in Chromium, built for [#335](https://github.com/pvliesdonk/whatshisname/issues/335). How the browser behaves underneath them: [reference](reference/quality-floor-checks.md).

`client/e2e/floor.ts` holds the checks. Each one looks at what the page shows at the time, counts only what is visible (a closed menu has no box and takes no focus), and returns what falls below the floor, named:

- **Touch targets:** every control (a link, a button, a field, and the ARIA roles of a control) measures at least 44 px each way. axe's own `target-size` rule asks for 24 px. Material sizes some components at 48 px, as m3-svelte's tabs are; the check holds every control to 44. A radio button or checkbox drawn transparent behind its label, as a tab is, is measured by its label, which is what a finger taps.
- **Fields:** the text of every field someone types into is at least 16 px. A radio button, a checkbox, a slider, a picker and an input that is a button are not counted. No page has a field yet, so on the client this check finds nothing to measure until the screens bring one.
- **Contrast and the rest of WCAG AA:** axe's WCAG 2.2 A and AA rules, run in each scheme. A colour pair axe cannot decide (it lists the pair as incomplete) fails the check too, so a scheme axe could not read does not pass unseen.
- **Keyboard focus:** keyboard Tab reaches every control it stops at, and each one, once its animations have ended, matches `:focus-visible` and shows a ring of at least 2 px that it does not show unfocused: an outline, or a box shadow's spread, which is how m3-svelte draws it. Tab passes over a disabled control, one inside an `inert` subtree, and all but one radio button of a group, so those are not expected. A radio button drawn transparent behind its label, as a tab is, is read for its ring on the label. Another control that draws its ring on another element (m3-svelte's checkbox, radio, switch and slider do) would fail; none is on a page yet.
- **Reduced motion:** with reduced motion emulated, no element or the boxes CSS draws before and after it has a transition or a CSS animation that takes time, or smooth scrolling, and no animation runs, a Web Animation started by script included. The check runs after keyboard focus has moved, so m3-svelte's focus animation has run.

`client/e2e/quality-floor.spec.ts` runs the checks on each state the client shows, each reached from a fresh page: today's page, its open menu, the alert that logging out is not possible, the notice that the login has ended, the notice that someone has logged out, and the sample campaign's first list, second list and empty list (Main screen). A state reached by tapping a tab waits for the tabs to come to rest, the ripple of the tap included ([reference](reference/quality-floor-checks.md), Where this project departs from the subject). Each state is checked in light and in dark, and once under reduced motion. A screen adds its states to the list.

`client/e2e/floor-checks.spec.ts` runs each check on a page written to fall below the floor, plain markup without the theme, so that a check's silence on the client means something: a button 30 px high, a field in 14 px type, a button whose focus shows no ring, one whose ring is there unfocused too, a button that lets go of focus, a transition, smooth scrolling and a script's animation under reduced motion, and grey text on white. It also checks that the focus check expects no stop Tab passes over, and waits neither for an animation that repeats for ever nor for a paused one; that the target check measures a radio button drawn transparent by its label on the label, and the focus check reads its ring there; and that the field check passes over a radio button and a checkbox, which take no typing.

A component or a route takes its colours and its typeface from the theme and names none of its own, so the look changes in the theme alone (design page, sections 10 and 11). `make lint-client` holds that, in two halves ([reference](reference/stylelint-separation.md)):

- **Styles:** stylelint (`client/stylelint.config.js`) reads every `src/**/*.svelte`, its `<style>` blocks and `style` attributes, and refuses a hex colour, a named colour, a colour function (`rgb()`, `oklch()`, `light-dark()`, `contrast-color()` and the rest), a colour mixed from the theme's (`color-mix()`, which makes a new colour, so belongs in the theme), `font-family`, m3-svelte's font properties (`--m3-font` and the others starting so), and a `font` shorthand other than a global keyword or a value taken whole from the theme (`var(...)`). `transparent`, `currentColor` and `inherit` name no colour and stay allowed, and so does giving one theme property another's value (`--m3c-primary: var(--m3c-tertiary)`). The theme's own `.css` files are outside the glob.
- **Markup:** ESLint refuses every inline style, a `style` attribute or a `style:` directive (`svelte/no-inline-styles`), since a value chosen by script would slip past stylelint; a component that needs one silences the rule on that line with its reason. A Svelte transition (`transition:`, `in:`, `out:`) stays allowed: it writes an animation, which the reduced-motion rule makes take no time, and a transition of the project's own that sets a colour would be caught in review. It also refuses a `<style>` block in another language than CSS (`svelte/block-lang`): stylelint skips one it has no syntax for. The same rule asks for TypeScript in `<script>`, as every component is written.

`client/tests/separation.test.ts` lints short components with the project's configuration and checks each case refused and allowed. Not covered: system colours such as `Canvas`, colours in SVG files, and a `style` prop passed to a component.

Not covered by the floor yet: Safari's engine, [#336](https://github.com/pvliesdonk/whatshisname/issues/336).
