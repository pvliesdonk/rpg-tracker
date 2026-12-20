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
- Material's type roles as classes for the project's own components (`type-title-large`, `type-body-medium`). `svelte-check` does not know `@apply`, so a component cannot apply a role in its own style.
- One rule widening every icon-only button (`icon-full`) to at least 44 px (`min-width: 2.75rem`). m3-svelte writes its width as `2.5rem`, not through `--m3-density`. Like the chips' rule below, this reaches into the library's markup.
- One rule raising every chip to at least 44 px (`min-height: 2.75rem`). m3-svelte writes a chip's height as `2rem`, not through `--m3-density`. The rule picks the chips out by their variant classes (`input`, `assist`, `general`), which reaches into the library's markup and can break when it changes. No page shows a chip yet.
- Under `prefers-reduced-motion: reduce`, one rule stopping every CSS transition and animation. m3-svelte itself stops only its ripple. A Web Animation started by script, such as the indicator of `VariableTabs`, is not reached.

`vite.config.ts` adds two things m3-svelte needs. `vite-plugin-functions-mixins` turns `@function` and `@apply` into plain CSS at build time. `build.cssTarget: "esnext"` keeps the minifier from rewriting `light-dark()`.

`src/app.html` sets `color-scheme: light dark` before the stylesheet loads, and gives the browser's own bar the theme's ground. That is two `theme-color` values, `#fff8f6` for light and `#1a110e` for dark, chosen by `media`. `client/tests/theme-color.test.ts` fails when they differ from `--m3c-surface`. The app offers no light or dark setting of its own (design page, section 8).

Log in again, in the layout's notice that a login has ended, is a filled m3-svelte `Button`: a link that loads the page afresh.

`client/e2e/look.spec.ts` checks the built page at phone width in Chromium:

- in light and in dark, the page's ground is `--m3c-surface` and its typeface starts with `system-ui`;
- the menu's button measures at least 44 px each way, and Log out at least 44 px high;
- under reduced motion, no element keeps a transition or a CSS animation.

## Top bar

`client/src/lib/view/TopBar.svelte` is the app's top bar (design page, section 9), built for [#334](https://github.com/pvliesdonk/whatshisname/issues/334). The page renders it and fills its menu:

- The title is the page's one heading (`h1`), in Material's title large. Until Capture at the table brings campaigns, it is the notebook's name; the campaign's name and the session button come with [#3](https://github.com/pvliesdonk/whatshisname/issues/3).
- At the trailing edge, an icon-only m3-svelte `Button` ("Menu", from the message catalogue) opens the menu. It is 44 px each way.
- The menu is a `popover="auto"` placed right after the button, which points at it with `popovertarget` ([reference](reference/popover-menu.md)). The browser closes it on Escape, on a tap outside and on the button, and draws it in the top layer, under the bar at its trailing edge. Inside is m3-svelte's `Menu` box. The component gives the menu's id to its content, so a control in it can close it.
- The page's menu holds who is logged in, the server's version, and Log out, the three things the page showed before. Log out is a text button that closes the menu as it logs out (`popovertargetaction="hide"`). What logging out says, an alert, shows in the page, not in the menu, so it is seen once the menu has closed.
- The name and the version keep their polite live region and status. While the menu is closed they are out of the accessibility tree, so what they say is reached by opening the menu ([reference](reference/popover-menu.md), What a hidden popover hides).

`client/e2e/top-bar.spec.ts` checks in Chromium that the menu opens and holds the three, that Escape closes it and gives focus back to its button, that a tap outside closes it, and that choosing Log out closes it while its alert shows. `client/src/lib/view/TopBar.svelte.test.ts` checks the heading, the button's name and target, and the id given to the menu's content.

The quality floor over every page and screen is [#335](https://github.com/pvliesdonk/whatshisname/issues/335), and Safari's engine is [#336](https://github.com/pvliesdonk/whatshisname/issues/336).
