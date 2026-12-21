// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The look's separation, for stylesheets (design page, section 11): a
// component or a route takes its colours and its typeface from the theme
// (src/lib/theme/), never names one of its own. `npm run lint` runs it over
// src/**/*.svelte, the <style> blocks and style attributes postcss-html reads
// out of them; the theme's own .css files are not in that glob. A style:
// directive is ESLint's (svelte/no-inline-styles). What each rule catches and
// misses: docs/design/reference/stylelint-separation.md.

/** @type {import('stylelint').Config} */
export default {
	customSyntax: 'postcss-html',
	rules: {
		// #a0522d, and red, white and the other named colours. transparent,
		// currentColor and inherit name no colour and stay allowed.
		'color-no-hex': true,
		'color-named': 'never',
		// A colour written as a function, or one mixed from the theme's: a mix
		// is a new colour, and belongs in the theme.
		'function-disallowed-list': [
			'rgb',
			'rgba',
			'hsl',
			'hsla',
			'hwb',
			'lab',
			'lch',
			'oklab',
			'oklch',
			'color',
			'color-mix',
			'light-dark',
			'color-contrast',
			'contrast-color',
			'device-cmyk',
			// CSS Color HDR's, and its colour made from another's alpha.
			'ictcp',
			'jzazbz',
			'jzczhz',
			'hdr-color',
			'alpha'
		],
		// A typeface, named or set through m3-svelte's font properties
		// (--m3-font, --m3-font-body, --m3-font-mono).
		'property-disallowed-list': ['font-family', '/^--m3-font/'],
		// The font shorthand names a typeface too; its global keywords and a
		// value taken whole from the theme (var(...)) do not.
		'declaration-property-value-disallowed-list': {
			font: ['/^(?!(?:inherit|initial|unset|revert|revert-layer)$|var\\()/']
		}
	}
};
