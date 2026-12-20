# The look

The client's look is Material 3, built on m3-svelte ([decision 0008](../decisions/0008-material-look.md)). [The design page](../superpowers/specs/2026-12-20-notebook-look-design.md) is the plan for all of it. This page describes what is built: today, the theme's colours. Built for [#333](https://github.com/pvliesdonk/whatshisname/issues/333), milestone A look of its own.

## Colours

One seed colour gives every colour: copper, `#A0522D` (design page, section 6).

- `client/scripts/generate-theme.ts` holds the seed (`SEED`). `npm run theme`, run in `client/`, writes `client/src/lib/theme/colours.css` from it. The stylesheet is committed and never edited by hand: to change the accent, change the seed and regenerate it. Prettier skips it.
- The stylesheet sets `color-scheme: light dark` on `:root`. It holds every `--m3c-*` property that m3-svelte's components read, each as a `light-dark()` pair inside `@layer tokens`, so it follows the device's light or dark setting.
- The colours come from `genCSS` in m3-svelte's `etc/colors` and from `@ktibow/material-color-utilities-nightly`, the fork of Material Color Utilities that m3-svelte builds on. The scheme is tonal spot at contrast level 0, by the 2021 colour specification. That gives exactly the values in the design page's section 6 table. The 2025 specification, which m3-svelte's documentation uses in its example, gives other values, lower in contrast for text on surfaces. So section 8's rule (the generator wins over the table) changed nothing.
- The dim, bright and fixed roles are left out. Of what m3-svelte ships, only its Tailwind styles read them, and the client does not use those.

Two tests hold the colours:

- `client/tests/scripts/generate-theme.test.ts` fails when the committed stylesheet differs from what the seed gives.
- `client/src/lib/theme/contrast.test.ts` measures, in the stylesheet that ships, every text colour against every ground the design page draws it on, in light and in dark, and fails below WCAG's AA level for text, 4.5:1. The pairs are on-primary, on-primary-container and on-secondary-container on their containers; on-surface and on-surface-variant on the surface and its low, default and highest containers; and primary on the surface and its low and default containers.

No component uses the colours yet: the client does not load the stylesheet.
