---
type: Reference
title: "Design systems a Svelte 5 client can build on: Material 3 and its alternatives"
description: What Material 3 (Material Web, m3-svelte, Svelte Material UI, Material Color Utilities), Bits UI, Ark UI, shadcn-svelte, Skeleton, daisyUI, Carbon, Web Awesome, Open Props and Radix Colors are, their versions and status, and for each how it is themed, how it follows the device's light or dark setting, whether it needs Tailwind, and what its controls measure by default.
subject_version: "m3-svelte 7.3.0, @material/web 2.5.0, svelte-material-ui 9.0.6, @material/material-color-utilities 0.4.0, bits-ui 2.24.3, @ark-ui/svelte 5.25.4, shadcn-svelte 1.8.2, @skeletonlabs/skeleton-svelte 5.0.7, daisyui 5.8.3, carbon-components-svelte 0.114.12, Web Awesome 3.16.0, open-props 1.7.23, @radix-ui/colors 3.0.0"
valid_for: "m3-svelte 7.x, bits-ui 2.x, Skeleton 5.x, daisyUI 5.x, Svelte 5.x"
generated:
  by: process:researching-references
  at: 2026-12-20T10:00:00+00:00
stale_after: 2027-06-20T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-20T10:15:00+00:00
status: stable
sources:
  - id: npm-registry
    title: npm registry metadata (dist-tags, time, license, peerDependencies) for each package named on this page
    resource: https://registry.npmjs.org/bits-ui
    accessed: 2026-12-20
  - id: gh-repos
    title: GitHub API repository metadata (archived, pushed_at) for each repository named on this page
    resource: https://api.github.com/repos/huntabyte/bits-ui
    accessed: 2026-12-20
  - id: mw-repo
    title: material-components/material-web, README, docs/roadmap.md, docs/quick-start.md and docs/theming
    resource: https://github.com/material-components/material-web
    accessed: 2026-12-20
  - id: m3s-docs
    title: m3-svelte 7.3.0, the documentation shipped in the package (llms/getting-started.md, theming.md, customizing.md)
    resource: https://registry.npmjs.org/m3-svelte/-/m3-svelte-7.3.0.tgz
    accessed: 2026-12-20
  - id: smui-repo
    title: hperrin/svelte-material-ui, README and the theming documentation
    resource: https://github.com/hperrin/svelte-material-ui
    accessed: 2026-12-20
  - id: mcu-repo
    title: material-foundation/material-color-utilities, README, typescript/README.md and typescript/utils/theme_utils.ts
    resource: https://github.com/material-foundation/material-color-utilities
    accessed: 2026-12-20
  - id: bits-intro
    title: Bits UI documentation, Introduction
    resource: https://bits-ui.com/docs/introduction/llms.txt
    accessed: 2026-12-20
  - id: bits-styling
    title: Bits UI documentation, Styling
    resource: https://bits-ui.com/docs/styling/llms.txt
    accessed: 2026-12-20
  - id: bits-1995
    title: "Bits UI issue 1995, 'scroll-lock sets inline styles, breaks CSP with hashed style-src'"
    resource: https://github.com/huntabyte/bits-ui/issues/1995
    accessed: 2026-12-20
  - id: ark-docs
    title: Ark UI documentation index
    resource: https://ark-ui.com/llms.txt
    accessed: 2026-12-20
  - id: shadcn-theming
    title: shadcn-svelte documentation, Theming
    resource: https://www.shadcn-svelte.com/docs/theming.md
    accessed: 2026-12-20
  - id: shadcn-dark
    title: shadcn-svelte documentation, Dark mode for Svelte
    resource: https://www.shadcn-svelte.com/docs/dark-mode/svelte.md
    accessed: 2026-12-20
  - id: skel-mode
    title: Skeleton documentation, Light and dark mode
    resource: https://www.skeleton.dev/docs/svelte/guides/mode.md
    accessed: 2026-12-20
  - id: skel-themes
    title: Skeleton documentation, Themes
    resource: https://www.skeleton.dev/docs/svelte/design/themes.md
    accessed: 2026-12-20
  - id: daisy-docs
    title: daisyUI 5 documentation for language models
    resource: https://daisyui.com/llms.txt
    accessed: 2026-12-20
  - id: carbon-repo
    title: carbon-design-system/carbon-components-svelte, README
    resource: https://github.com/carbon-design-system/carbon-components-svelte
    accessed: 2026-12-20
  - id: wa-docs
    title: Web Awesome documentation index
    resource: https://webawesome.com/llms.txt
    accessed: 2026-12-20
  - id: op-repo
    title: argyleink/open-props, README
    resource: https://github.com/argyleink/open-props
    accessed: 2026-12-20
  - id: radix-scale
    title: Radix Colors documentation, Understanding the scale
    resource: https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale
    accessed: 2026-12-20
  - id: tw-theme
    title: Tailwind CSS documentation, Theme variables
    resource: https://tailwindcss.com/docs/theme
    accessed: 2026-12-20
  - id: tw-dark
    title: Tailwind CSS documentation, Dark mode
    resource: https://tailwindcss.com/docs/dark-mode
    accessed: 2026-12-20
  - id: pico-repo
    title: picocss/pico, README
    resource: https://github.com/picocss/pico
    accessed: 2026-12-20
---

# Design systems a Svelte 5 client can build on

The owner does not want to design a system from nothing, knows Material
Design, and asked what else there is
([#309](https://github.com/pvliesdonk/rpg-tracker/issues/309)). This page
records what each candidate is and how it meets what the product spec's
section 9 and the acceptance of A look of its own ask: every visual value in
one file of CSS custom properties, light and dark following the device,
nothing fetched from another host, and the quality floor. It judges nothing;
the design page for #309 does.

## Scope

- Covers: status, licence, how each is delivered, how each is themed and
  follows the device's setting, and default control sizes.
- Does not cover: how any of them looks, their full component lists, their
  behaviour in a browser (nothing was rendered), or React-only systems.
- Depended on by: the design page that answers #309 under
  `docs/superpowers/specs/`. No code depends on it yet.

Counts of files and of occurrences below come from the package published to
npm at the version named, unpacked and searched without installing it; they
are marked `[observed: package]`.

Measurements marked `[observed: trial]` come from a throwaway project outside
the repository: m3-svelte 7.3.0 with Svelte 5 and Vite 8, set up as its
getting-started says, with a theme generated from one seed colour by the
script in its theming notes. The page held a top bar, six chips, four list
rows, a text field, a multi-line text field, two buttons and a floating
button. It was built and opened in headless Chromium (Playwright 1.66) at
412 px wide, in the light and the dark colour scheme, with and without
reduced motion, and checked with axe-core 4.14.1 under the tags the
repository's browser test uses.

## Claims

### Material 3

- **Material Web** (`@material/web` 2.5.0, 15 July 2026, Apache-2.0) is
  Google's set of web components. [source: npm-registry] Its roadmap says
  "MWC is currently in maintenance mode". [source: mw-repo]
- Material Web themes through custom properties named `--md-sys-color-*` and
  `--md-ref-typeface-*`, and its quick start loads Roboto from
  fonts.googleapis.com. [source: mw-repo]
- **m3-svelte** (7.3.0, 1 December 2026, `Apache-2.0 OR GPL-3.0-only`) is
  Material 3 written as Svelte components; its peers are `svelte ^5.40.0`,
  `vite-plugin-functions-mixins ^0.5.0` and
  `@ktibow/material-color-utilities-nightly`. [source: npm-registry] Its
  repository was last pushed on 19 December 2026. [source: gh-repos]
- m3-svelte's colours are custom properties: "Colors are the `--m3c-*`
  variables", and "Your theme defines them, usually as `light-dark()` pairs
  on `:root`, so they follow the user's light/dark preference". The theme is
  a stylesheet in the application, generated by a script from one source
  colour or copied from the project's theme editor. [source: m3s-docs]
- m3-svelte needs `build: { cssTarget: "esnext" }` in Vite, which "stops the
  minifier from rewriting `light-dark()`". [source: m3s-docs]
- m3-svelte's sizes are not custom properties: a component's height is
  written as `--m3-density(2.5rem)`, [observed: package,
  `buttons/Button.svelte`] a CSS function of which the documentation says
  "Your app must define it". [source: m3s-docs] Its radii (`--m3-shape-*`), shadows
  (`--m3-elevation-*`), durations and font family (`--m3-font`) are custom
  properties; its type scale is a set of mixins with the sizes written in
  the package. [observed: package]
- m3-svelte's default button is size `"s"`, 2.5rem (40 px) high.
  [observed: package, `buttons/Button.svelte`] Its text field is 3.5rem high
  with a 1rem font. [observed: package]
- The application's definition of `--m3-density` moves every size written
  through it at once: with `result: calc(var(--size) + 0.25rem)` a button
  measured 44 px and a text field 60 px, against 40 px and 56 px with
  `result: var(--size)`. A two-line list row measured 76 px and the floating
  button 56 px. [observed: trial]
- A chip's height is written as `2rem` and not through `--m3-density`; it
  measured 32 px under both definitions, with no larger area to touch
  around it. A rule in the application's stylesheet on the chips' `button`
  elements (`min-height: 2.75rem`) made them 44 px. [observed: package]
  [observed: trial]
- Text typed in m3-svelte's fields measured 16 px. [observed: trial]
- With a keyboard, the focused chip showed a 3 px outline and matched
  `:focus-visible`. [observed: trial]
- In m3-svelte, `prefers-reduced-motion` occurs in one JavaScript file, where
  it stops the ripple, and in no stylesheet. [observed: package] With
  reduced motion on, 27 elements of the trial page still had a transition
  of more than zero seconds, as many as with it off; a rule in the
  application's stylesheet under `prefers-reduced-motion: reduce` setting
  `transition: none !important` and `animation: none !important` on every
  element brought that to none. [observed: trial] That rule also takes away
  m3-svelte's keyboard focus ring, which is an animation's end state; the
  theme makes durations zero instead ([checking the quality floor in a
  browser](quality-floor-checks.md), How m3-svelte draws keyboard focus).
- The trial page followed the colour scheme with no script of its own, had
  no axe violation in either scheme with the generated theme, and asked no
  host but its own for anything, fonts included. [observed: trial] The
  trial used the roles of one generated scheme and no extra colours, so it
  says nothing of eight list colours.
- A colour property set on an element around a component recolours that
  component only, since the properties inherit: chips each wrapped in an
  element that set `--m3c-outline`, `--m3c-on-surface-variant`,
  `--m3c-secondary-container` and `--m3c-on-secondary-container` to one of
  six colours took that colour for their outline and label, and as their
  fill when selected, in both colour schemes and with no axe violation.
  [observed: trial]
- An element of the application's own (a list header filled with the list's
  colour) and a grid drawn as the page's background sat beside and under the
  components without the library objecting. [observed: trial]
- Setting the `--m3-shape-*` properties changed a chip's corner radius but
  not a default button's, which stayed 20 px. [observed: trial]
- The Vite plugin reads every stylesheet under the project for a definition
  of a function: a second file defining `--m3-density` replaced the
  application's own in the build. [observed: trial]
- m3-svelte's getting-started installs its font from
  `@fontsource-variable/google-sans-flex`, a package. [source: m3s-docs] Its
  components and the stylesheets under `etc/` name no other host; one of
  the documentation's examples imports a font from fonts.googleapis.com.
  [observed: package]
- "You can't set `class` on M3 Svelte components". [source: m3s-docs] It and
  the Vite plugin it requires each have one maintainer on npm.
  [source: npm-registry]
- **Svelte Material UI** (9.0.6, 14 October 2026, Apache-2.0) is themed by
  compiling Sass with its `smui-theme` tool; without Sass "you can set a
  subset of the theme options with CSS variables", of which it lists 24
  named `--mdc-theme-*`. [source: smui-repo] That it follows
  Material 2 and not Material 3 is an inference from those `mdc` names.
  [unverified] Its README names no Material version.
- **Material Color Utilities** (`@material/material-color-utilities` 0.4.0,
  21 January 2026, Apache-2.0) builds a colour scheme from one source colour.
  [source: npm-registry] [source: mcu-repo]
- It also builds colours a scheme has no role for: `themeFromSourceColor`
  takes an array of custom colours, and for each gives four roles in light
  (tones 40, 100, 90 and 10 of its palette) and four in dark (tones 80, 20,
  30 and 90): the colour, the colour on it, a container, and the colour on
  the container. With `blend: true` the colour is first shifted towards the
  source colour. [source: mcu-repo]
- That a pair of tones 40 and 100, or 80 and 20, always meets WCAG AA for
  text is Material's design intent and was not checked here. [unverified] A
  contrast test over the generated values settles it for the values in use.
- Its `applyTheme` sets the properties on an element from JavaScript, for
  the one theme it is told; its README's example picks that theme with
  `matchMedia`. [source: mcu-repo] Running a scheme generator in a build
  script and writing both themes to a stylesheet avoids that. m3-svelte's
  documentation does so with `genCSS` from `m3-svelte/etc/colors` and a fork
  of the library, `@ktibow/material-color-utilities-nightly`, not with
  Google's package. [source: m3s-docs]

### Behaviour without a look

- **Bits UI** (`bits-ui` 2.24.3, 19 December 2026, MIT, peer
  `svelte ^5.33.0`) is a set of Svelte components with no styling: "Most
  components ship completely unstyled, with the exception of those required
  for core functionality. No CSS resets, no design system assumptions. You
  bring the styles using standard `class` props or `data-*` attributes".
  [source: npm-registry] [source: bits-intro] The package holds
  no CSS file. [observed: package]
- Bits UI lists "WAI-ARIA compliance" among its features. [source: bits-intro]
- Bits UI sets some styles inline from script; an issue that this broke a
  content security policy with a hashed `style-src` is closed as fixed in
  2.19.3. [source: bits-1995] How it behaves under a strict policy was not run.
  [unverified]
- **Ark UI** (`@ark-ui/svelte` 5.25.4, 10 December 2026, MIT, peer
  `svelte >=5.29.0`) is likewise unstyled and built on Zag.js state machines.
  [source: npm-registry] [source: ark-docs] It is styled through
  `data-scope` and `data-part` attributes. [unverified] Its Styling guide,
  which the index links, says so; the guide is not among this page's
  sources.
- **Melt UI** does not pass a six-month test of recency: `melt` 0.44.0 is of
  4 January 2026 and `@melt-ui/svelte` 0.86.6 of 28 March 2025.
  [source: npm-registry]

### Systems on Tailwind

- **Tailwind CSS** itself (`tailwindcss` 4.3.5, 6 November 2026, MIT) has no
  components. Its Vite plugin, `@tailwindcss/vite`, accepts Vite 8.
  [source: npm-registry]
- A Tailwind theme is custom properties in a stylesheet: values written in
  an `@theme` block become utilities and are put on `:root` as CSS
  variables, and "`--color-*: initial`" removes the default colours so that
  only the project's own exist. [source: tw-theme]
- Tailwind's `dark` variant follows the device: "By default this uses the
  `prefers-color-scheme` CSS media feature". [source: tw-dark]

- **shadcn-svelte** (CLI 1.8.2, 25 November 2026, MIT) copies its components'
  source into the repository that uses it. [source: npm-registry] Its theming
  page is written in Tailwind 4's syntax (`@theme inline`) without naming
  the version. [source: shadcn-theming]
- shadcn-svelte's tokens "live in your CSS file under `:root` and `.dark`";
  its documented dark mode installs `mode-watcher`.
  [source: shadcn-theming] [source: shadcn-dark] That package is script: it
  sets the class and follows the device's setting. [unverified] Its README
  says so and is not among this page's sources.
- **Skeleton** (`@skeletonlabs/skeleton-svelte` 5.0.7, 1 December 2026, MIT,
  peer `svelte ^5.40.0`) needs Tailwind 4: its stylesheet package,
  `@skeletonlabs/skeleton`, has the peer `tailwindcss ^4.0.0`.
  [source: npm-registry]
- A Skeleton theme is one stylesheet of custom properties under a
  `[data-theme]` selector: colour scales with their contrast colours, type,
  spacing, radii and border widths. [source: skel-themes] The count of about
  247 properties is from one shipped theme. [observed: package]
- Skeleton follows the device by default: under the heading "Media
  Strategy" it says "Enabled by default. Uses CSS's prefers-color-scheme and
  sets the active mode based on operating system settings".
  [source: skel-mode]
- Skeleton's core stylesheet holds no `prefers-reduced-motion` rule.
  [observed: package] Its default button height of about 30 px is worked out
  from its padding formula, not measured. [unverified]
- **daisyUI** (5.8.3, 26 November 2026, MIT) puts CSS and no script in the
  page; the package itself is a Tailwind plugin that runs at build time:
  "You must use Tailwind CSS 4 with daisyUI 5". [source: npm-registry]
  [source: daisy-docs]
- A daisyUI theme is 28 custom properties (20 colours, three radii, two
  sizes, a border width, depth and noise); its buttons and inputs are 40
  px high with a 0.875rem font. [observed: package]
- **Flowbite Svelte** (1.33.1, MIT) was last released on 7 April 2026, more
  than six months before this page. [source: npm-registry]

### Other styled systems

- **Carbon for Svelte** (`carbon-components-svelte` 0.114.12, 13 December
  2026, Apache-2.0) themes through `--cds-*` custom properties.
  [source: npm-registry] [source: carbon-repo] Its `all.css` has a
  `theme=system` selector under `prefers-color-scheme: dark`.
  [observed: package]
- Carbon's components are written with `export let`, not with runes, and its
  stylesheets fetch IBM Plex from `1.www.s81c.com`. [observed: package] Its
  README gives a way out of the font: with the `--ccs-font-*` properties set,
  "Plex is then never requested". [source: carbon-repo]
- Carbon's package runs IBM's telemetry tool when it is installed
  (`scripts.postinstall`). [source: npm-registry]
- **Web Awesome** (3.16.0, 9 December 2026, MIT) is a set of web components
  themed through `--wa-*` custom properties. [source: npm-registry]
  [source: wa-docs]
- Web Awesome's dark theme is applied with a `wa-dark` class, and its icons
  load from a content delivery network unless a path is set. No stylesheet
  in the package holds `prefers-color-scheme`; the documentation shipped in
  it sets the class from a `matchMedia` script. [observed: package]
- **Pico CSS** is no longer maintained: its README says "Pico CSS is no
  longer maintained". [source: pico-repo]

### Values only

- **Open Props** (1.7.23, 31 January 2026, MIT) is a library of custom
  properties for sizes, type, shadows, easings and colours, with no
  components. [source: npm-registry] [source: op-repo]
- **Radix Colors** (`@radix-ui/colors` 3.0.0, 2 October 2023, MIT) is a set
  of twelve-step colour scales, each with a light and a dark form; its
  contrast guarantee for steps 11 and 12 is stated in APCA, not in WCAG's
  ratio, and holds on a step 2 background of the same scale.
  [source: npm-registry] [source: radix-scale]

### What the Sofia Sans faces of the first direction need

- `@fontsource-variable/sofia-sans-semi-condensed` and
  `@fontsource-variable/sofia-sans-extra-condensed` (both 5.3.1, 6 December
  2026) carry the faces as files under the SIL Open Font License 1.1, so a
  build can ship them without a font service. [source: npm-registry]

## Where this project departs from the subject

The client is built on m3-svelte ([decision 0008](../../decisions/0008-material-look.md); [the look](../look.md)). It departs from m3-svelte's documentation in two places:

- Its theme script (`client/scripts/generate-theme.ts`) passes `specVersion: "2021"`, where the documentation's example passes `"2025"`. With the seed `#A0522D`, tonal spot and contrast level 0, the fork gives different colours under the two specifications. Under 2021, and with no `specVersion` at all, it gives the values the owner approved on #309. Under 2025, `--m3c-on-surface` is `#3e2f29` on a light surface of `#fff8f6`, against 2021's `#231a16`. [observed: package, `@ktibow/material-color-utilities-nightly` 0.4.1772748028000 with m3-svelte 7.3.0, 20 December 2026]
- It installs no font package. The documentation's getting-started installs `@fontsource-variable/google-sans-flex`. The client uses the phone's own typeface instead (design page, section 7).

## Not covered

- How any candidate but m3-svelte looks or measures in a browser, and its
  contrast in either theme. Rendering it settles that.
- m3-svelte's dialog, bottom sheet and snackbar: the trial rendered none of
  them, so their sizes, focus handling and motion are not known. Its
  `Menu` is only a styled box (a `div` on `--m3c-surface-container` at
  elevation 2), and `MenuItem` a button that requires `onclick`; neither
  opens, closes or handles focus. Its `SplitButton` opens its menu in a
  `<details>` closed by a window click listener. [observed: package, 7.3.0]
  How the client opens a menu: [the popover reference](popover-menu.md).
- Whether m3-svelte's type sizes can be changed from the application's
  stylesheet: its type scale is mixins, and no way to redefine one is
  documented.
- Behaviour under a strict content security policy. The notebook sets none
  today.
- The Material 3 guidelines themselves (m3.material.io): its type scale,
  shape scale and touch-target guidance were not read. They are owed before
  any token takes its value from them.
