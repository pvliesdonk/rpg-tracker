---
type: Reference
title: "Refusing colours and typefaces in Svelte components: stylelint with postcss-html, and eslint-plugin-svelte's style rules"
description: Which stylelint 18 rules refuse a colour or a typeface, how postcss-html reads a .svelte file's style blocks and style attributes and what it skips, and which eslint-plugin-svelte rules cover style directives and a block's language.
subject_version: "stylelint 18.2.0; postcss-html 2.0.1; eslint-plugin-svelte 3.24.1"
valid_for: "stylelint 18.x; postcss-html 2.x; eslint-plugin-svelte 3.x"
generated:
  by: process:researching-references
  at: 2026-12-21T07:05:00+00:00
stale_after: 2027-06-21T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-21T07:06:00+00:00
status: stable
sources:
  - id: sl-package
    title: stylelint 18.2.0, package.json and LICENSE at the tag
    resource: https://github.com/stylelint/stylelint/blob/18.2.0/package.json
    accessed: 2026-12-21
  - id: sl-color-no-hex
    title: stylelint 18.2.0, rule color-no-hex (README and lib/rules/color-no-hex/index.mjs)
    resource: https://stylelint.io/user-guide/rules/color-no-hex/
    accessed: 2026-12-21
  - id: sl-color-named
    title: stylelint 18.2.0, rule color-named (README, lib/rules/color-named/index.mjs, lib/reference/keywords.mjs, lib/reference/properties.mjs)
    resource: https://github.com/stylelint/stylelint/blob/18.2.0/lib/rules/color-named/index.mjs
    accessed: 2026-12-21
  - id: sl-function-disallowed-list
    title: stylelint 18.2.0, rule function-disallowed-list
    resource: https://stylelint.io/user-guide/rules/function-disallowed-list/
    accessed: 2026-12-21
  - id: sl-property-disallowed-list
    title: stylelint 18.2.0, rule property-disallowed-list (README and lib/utils/matchesStringOrRegExp.mjs)
    resource: https://stylelint.io/user-guide/rules/property-disallowed-list/
    accessed: 2026-12-21
  - id: sl-declaration-value
    title: stylelint 18.2.0, rule declaration-property-value-disallowed-list
    resource: https://stylelint.io/user-guide/rules/declaration-property-value-disallowed-list/
    accessed: 2026-12-21
  - id: sl-options
    title: stylelint 18.2.0, user guide, Options (customSyntax, maxWarnings)
    resource: https://stylelint.io/user-guide/options/
    accessed: 2026-12-21
  - id: sl-cli
    title: stylelint 18.2.0, user guide, CLI (exit codes)
    resource: https://stylelint.io/user-guide/cli/
    accessed: 2026-12-21
  - id: postcss-html
    title: postcss-html 2.0.1, README and lib/html/extract-styles.js, lib/syntax/build-syntax-resolver.js at the tag
    resource: https://github.com/ota-meshi/postcss-html/tree/v2.0.1
    accessed: 2026-12-21
  - id: css-color-hdr
    title: CSS Color HDR Module Level 1, Editor's Draft
    resource: https://drafts.csswg.org/css-color-hdr-1/
    accessed: 2026-12-21
  - id: eps-no-inline-styles
    title: eslint-plugin-svelte 3.24.1, rule svelte/no-inline-styles (docs and source)
    resource: https://sveltejs.github.io/eslint-plugin-svelte/rules/no-inline-styles/
    accessed: 2026-12-21
  - id: eps-rules
    title: eslint-plugin-svelte 3.24.1, rule list and the style rules' docs
    resource: https://sveltejs.github.io/eslint-plugin-svelte/rules/
    accessed: 2026-12-21
---

# Refusing colours and typefaces in Svelte components

How the tools behind the look's separation check behave (`client/stylelint.config.js`, the separation block of `client/eslint.config.js`, #335): stylelint's rules for colours and typefaces, postcss-html reading `.svelte` files, and eslint-plugin-svelte's rules on inline styles and a block's language. It leaves out stylelint's other rules and shared configs.

## Scope

- Covers: `color-no-hex`, `color-named`, `function-disallowed-list`, `property-disallowed-list` and `declaration-property-value-disallowed-list`; `customSyntax: 'postcss-html'` on `.svelte` files; exit codes; `svelte/no-inline-styles` and `svelte/block-lang`.
- Does not cover: system colours (`Canvas`, `ButtonText`), colours in images or SVG files, a component's `style` prop.
- Depended on by: `client/stylelint.config.js`, `client/eslint.config.js`, `client/tests/separation.test.ts`, [The look](../look.md), The quality floor.

## Claims

### stylelint

- stylelint 18.2.0 is MIT-licensed and requires Node `^22.22.2 || ^24.15.0 || >=26.0.0`. [source: sl-package] The client requires Node 26 or later.
- `color-no-hex`: "Disallow hex colors." [source: sl-color-no-hex] Held by `client/tests/separation.test.ts`, "refuses a hex colour".
- `color-named: 'never'` reports a word only if it is in stylelint's list of the 148 named colours of CSS Color 4, which holds neither `transparent` nor `currentcolor`. So both stay allowed. [source: sl-color-named] Held by `client/tests/separation.test.ts`, "allows a keyword that names no colour".
- `color-named` skips the properties whose values are custom identifiers: `animation`, `animation-name`, `font`, `font-family`, `counter-increment`, `grid-row`, `grid-column`, `grid-area`, `list-style`, `list-style-type`. [source: sl-color-named]
- None of the five rules skips custom properties: each walks every declaration. [source: sl-color-named] `--m3c-primary: blue` is refused. [observed: `client/tests/separation.test.ts`, "refuses a named colour given to a theme property", stylelint 18.2.0]
- `function-disallowed-list` takes function names or `/regex/`. [source: sl-function-disallowed-list] The list refuses CSS Color 4 and 5's colour functions and CSS Color HDR's (`ictcp()`, `jzazbz()`, `jzczhz()`, `hdr-color()`, `alpha()`). [source: css-color-hdr]
- `property-disallowed-list` matches a property exactly unless the entry is a regular expression: "Any strings starting and ending with `/` are interpreted as regular expressions", otherwise a strict comparison. So `font` does not catch `font-family`; the docs use `"/^background/"` for a family of properties, and list `"--foo"` as a custom property. [source: sl-property-disallowed-list]
- In `declaration-property-value-disallowed-list`, "a regular expression value is matched against the entire value of the declaration, not specific parts of it." [source: sl-declaration-value] The `font` entry refuses any value but a global keyword or one starting `var(`.
- `customSyntax` "should be a string that resolves to a JS module that exports a PostCSS-compatible syntax". [source: sl-options]
- Exit codes: `1` fatal error, `2` lint problem, `64` invalid CLI usage, `78` invalid configuration file. With `--max-warnings`, more warnings than allowed also exit `2`. [source: sl-cli] [source: sl-options]

### postcss-html

- postcss-html lists Svelte components among the files it reads. [source: postcss-html]
- postcss-html 2.0.1 depends on htmlparser2 `^9.1.0`, which depends on a `domutils` 3 with known vulnerabilities; the first patched release is 4.1.0. `client/package.json` overrides it for postcss-html alone (#429), and the override can go once a postcss-html release brings a patched `domutils` itself. postcss-html imports only htmlparser2's parser and tokenizer, and the separation tests pass with the override. [observed: `npm ls domutils`, `npm audit` and `client/node_modules/postcss-html/lib/html/`, with domutils 4.1.2, 2026-12-22; `client/tests/separation.test.ts`]
- It reads `<style>` blocks and attributes named `style` (`name !== "style"` returns early), nothing else, so Svelte's `style:` directive is not read. [source: postcss-html] A hex colour in `style:color` passed stylelint. [observed: a probe component, stylelint 18.2.0, 2026-12-21]
- A `style` attribute holding a Svelte expression is still read around it: `style="color: {c}; background: red"` reports `red`. [observed: the research run, stylelint 18.2.0, 2026-12-21]
- A `<style lang="scss">` block is read with `postcss-scss` when that package can be resolved, and silently skipped when it cannot: the resolver returns `null` for a language it has no syntax for. [source: postcss-html] In the client, `postcss-scss` is there only as a dependency of `svelte-eslint-parser`, and the block was read; in a clean directory without it, the block was skipped with no error. [observed: `npm ls postcss-scss` in `client/`, and the research run, 2026-12-21] So whether a scss block is checked depends on how npm lays out the dependencies.

### eslint-plugin-svelte

- `svelte/no-inline-styles` "reports all attributes and directives that would compile to inline styles": a `style` attribute and a `style:` directive on an HTML element; transitions only with `allowTransitions: false` (the default is `true`). It is not in the recommended set, and dates from v2.35.0. [source: eps-no-inline-styles] Held by `client/tests/separation.test.ts`, "a component's markup".
- `svelte/block-lang` refuses a `lang` on `<script>` or `<style>` other than the configured ones; `null` means no `lang`, and the script option defaults to `null` too, so configuring it for styles also sets what scripts may use. [observed: package, eslint-plugin-svelte 3.24.1, `lib/rules/block-lang.js`] Held by `client/tests/separation.test.ts`, "refuses a <style> block in a language stylelint may not read".
- No eslint-plugin-svelte rule checks colour or font values in a `<style>` block; the plugin itself points there: "If you want to check inside the `style` attribute and `style` element, consider introducing Stylelint". [source: eps-rules]

## Where this project departs from the subject

- `color-mix()` and `light-dark()` are refused even between the theme's own colours: a mixed colour is a new colour, which belongs in the theme ([The look](../look.md), The quality floor).
- Every inline style is refused, not only one naming a colour or a font, since a script-chosen value would slip past stylelint. A component that needs one silences the rule on that line with its reason.

## Not covered

- System colours such as `Canvas`: `color-named` does not list them, and a probe component using one passed. [observed: a probe component, stylelint 18.2.0, 2026-12-21]
- A colour inside an SVG file or an image, and a `style` prop passed to a component (`no-inline-styles` looks at HTML elements only).
