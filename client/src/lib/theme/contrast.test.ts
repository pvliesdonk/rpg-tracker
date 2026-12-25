// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The contrast of every pair of colours the design page names (section 6),
// and of selected text, in the stylesheet that ships, light and dark, against WCAG 2.2's AA level
// for text: 4.5:1.

import { describe, expect, it } from 'vitest';
import stylesheet from './colours.css?raw';

/** Each text colour, with the colours the design page draws it on. */
const PAIRS: [text: string, grounds: string[]][] = [
	['on-primary', ['primary']],
	['on-primary-container', ['primary-container']],
	['on-secondary-container', ['secondary-container']],
	[
		'on-surface',
		[
			'surface',
			'surface-container-low',
			'surface-container',
			'surface-container-high',
			'surface-container-highest'
		]
	],
	[
		'on-surface-variant',
		[
			'surface',
			'surface-container-low',
			'surface-container',
			'surface-container-high',
			'surface-container-highest'
		]
	],
	// The selected tab, text buttons, and Add and send.
	['primary', ['surface', 'surface-container-low', 'surface-container']],
	// Selected text, as m3-svelte's recommended styles draw it.
	['on-tertiary-container', ['tertiary-container']]
];

const AA_TEXT = 4.5;

/** Reads every --m3c-* property's light and dark colour from the stylesheet. */
function colours(css: string): Map<string, [light: string, dark: string]> {
	const found = new Map<string, [string, string]>();
	for (const [, role, light, dark] of css.matchAll(
		/--m3c-([\w-]+): light-dark\((#[\da-f]+), (#[\da-f]+)\);/g
	)) {
		if (role && light && dark) found.set(role, [light, dark]);
	}
	return found;
}

/** WCAG 2.2's relative luminance of a #rgb or #rrggbb colour. */
function luminance(hex: string): number {
	const digits = hex.length === 4 ? hex.slice(1).replace(/./g, (d) => d + d) : hex.slice(1);
	const [r = 0, g = 0, b = 0] = [0, 2, 4].map((at) => {
		const channel = parseInt(digits.slice(at, at + 2), 16) / 255;
		return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
	});
	return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

/** WCAG 2.2's contrast ratio of two colours. */
function contrast(a: string, b: string): number {
	const [lighter, darker] = [luminance(a), luminance(b)].sort((x, y) => y - x);
	return ((lighter ?? 0) + 0.05) / ((darker ?? 0) + 0.05);
}

const theme = colours(stylesheet);
const cases = PAIRS.flatMap(([text, grounds]) =>
	grounds.flatMap((ground) =>
		(['light', 'dark'] as const).map((scheme) => ({ text, ground, scheme }))
	)
);

describe('the theme', { tags: ['small'] }, () => {
	it.each(cases)('draws $text on $ground in $scheme at AA contrast', ({ text, ground, scheme }) => {
		const side = scheme === 'light' ? 0 : 1;
		const fore = theme.get(text)?.[side];
		const back = theme.get(ground)?.[side];

		expect(fore, `--m3c-${text}`).toBeDefined();
		expect(back, `--m3c-${ground}`).toBeDefined();
		expect(contrast(fore ?? '', back ?? '')).toBeGreaterThanOrEqual(AA_TEXT);
	});
});

describe('contrast', { tags: ['small'] }, () => {
	it('measures black on white at 21:1 and a colour on itself at 1:1', () => {
		expect(contrast('#000', '#ffffff')).toBeCloseTo(21);
		expect(contrast('#8e4d2f', '#8e4d2f')).toBe(1);
	});
});
